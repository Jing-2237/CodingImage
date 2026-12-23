"""Plan a picture. Search, paint and visually review just one object group at a time."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import sys

from PIL import Image

if __package__:
    from .model import ask
    from .references import search
else:
    from model import ask
    from references import search

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SIZE = 2048, 1280


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def save(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def prompt(name):
    return (ROOT / "prompts" / (name + ".md")).read_text(encoding="utf-8")


def check_plan(plan):
    ids = []
    for layer in plan["layers"]:
        key = layer["id"]
        if not re.fullmatch("[a-z][a-z0-9_]{0,47}", key) or key in ids:
            raise ValueError(f"图层 id 重复或格式错误：{key}")
        if not set(layer["depends_on"]).issubset(ids):
            raise ValueError(f"{key} 只能读取先画好的图层。")
        if not all(layer[field] for field in ("name", "queries", "observe", "paint")):
            raise ValueError(f"{key} 缺少检索词或绘制指令。")
        ids.append(key)
    stack = plan["bottom_to_top"]
    if not ids or sorted(ids) != sorted(stack) or stack[0] != ids[0]:
        raise ValueError("合成顺序须包含所有图层各一次，底景在第一位。")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_lock(folder):
    record = read(folder / "approved.json")
    for name, expected in record["sha256"].items():
        if digest(folder / name) != expected:
            raise ValueError(f"已确认文件发生变化：{folder / name}")


def composite(plan, paths, current=None):
    result = Image.new("RGBA", SIZE)
    for key in plan["bottom_to_top"]:
        if current is not None and key == current[0]:
            result.alpha_composite(current[1])
        elif key in paths:
            with Image.open(paths[key]) as layer:
                result.alpha_composite(layer)
    return result


def canvas_layer(trial, first):
    x, y = read(trial / "offset.json")
    if not all(type(v) is int for v in (x, y)):
        raise ValueError("偏移量必须是整数像素。")
    with Image.open(trial / "object.png", formats=("PNG",)) as obj:
        if obj.mode != "RGBA" or obj.width * obj.height > 6 * SIZE[0] * SIZE[1]:
            raise ValueError("本层需要 RGBA 图像，扩展面积应在画幅六倍以内。")
        plate = Image.new("RGBA", SIZE)
        plate.alpha_composite(obj, (x, y))
    if first and plate.getextrema()[3][0] != 255:
        raise ValueError("底景必须铺满画布。")
    if not plate.getbbox() or not first and plate.getextrema()[3][0] == 255:
        raise ValueError("检查本层位置和透明区域，独立图层应有可见内容和透明背景。")
    return plate


def find_photos(folder, queries, count):
    # Cache one search per layer and query set. A follow-up query gets a fresh folder.
    tag = hashlib.sha256(json.dumps([queries, count]).encode()).hexdigest()[:12]
    ref = folder / ("refs-" + tag)
    manifest = ref / "sources.json"
    if not manifest.is_file():
        print("  搜索", " / ".join(queries), flush=True)
        ref.mkdir(exist_ok=True)
        data = search(queries, ref, limit=count)
        save(manifest, data)
    items = read(manifest)
    images = [ref / item["path"] for item in items]
    if not images or any(digest(path) != item["sha256"] for path, item in zip(images, items)):
        raise ValueError(f"参考图不完整：{ref}")
    return images, items


def make_brief(plan, spec, number, sources, feedback):
    ordered = " → ".join(plan["bottom_to_top"])
    names = [f"参考 {i}　{r['title']}（{r['query']}）" for i, r in enumerate(sources, 1)]
    if number > 1:
        names.append("上一层合成图")
    parts = [f"作品《{plan['title']}》", plan["composition"], "从底到顶：" + ordered,
             f"本轮只画第 {number} 步 {spec['name']}（{spec['id']}）",
             "看图要点\n" + spec["observe"], "绘制要求\n" + spec["paint"],
             "可读取的独立图层：" + (", ".join(spec["depends_on"]) or "无"),
             "附图顺序\n" + "\n".join(names)]
    if feedback:
        parts.append("上一轮需要修正的地方\n" + feedback)
    return "\n\n".join(parts)


def prepare_trial(trial, spec, previous, paths, prior):
    trial.mkdir()
    shutil.copyfile(HERE / "render_layer.py", trial / "render_layer.py")
    shutil.copyfile(ROOT / "garden" / "art.py", trial / "art.py")
    previous.save(trial / "previous.png")
    (trial / "inputs").mkdir()
    for key in spec["depends_on"]:
        shutil.copyfile(paths[key], trial / "inputs" / (key + ".png"))
    if prior and (prior / "draw.py").exists():
        shutil.copyfile(prior / "draw.py", trial / "draw.py")


def paint_one(args, plan, spec, number, folder, paths):
    previous = composite(plan, paths)
    prior = None
    feedback, queries = "", spec["queries"]
    ref_count = args.refs or 3
    attempts = sorted(folder.glob("try-[0-9]*"))
    if attempts:
        prior = attempts[-1]
        if (prior / "next.json").exists():
            todo = read(prior / "next.json")
            feedback, queries = todo["note"], todo["queries"]
            ref_count = args.refs or todo.get("refs", 3)

    if args.query:
        queries = args.query
        args.query = None
    for index in range(len(attempts) + 1, len(attempts) + 1 + args.attempts):
        photos, sources = find_photos(folder, queries, ref_count)
        trial = folder / f"try-{index:04d}"
        prepare_trial(trial, spec, previous, paths, prior)
        save(trial / "next.json", {"note": feedback, "queries": queries, "refs": ref_count})
        brief = make_brief(plan, spec, number, sources, feedback)
        inputs = photos + ([trial / "previous.png"] if paths else [])
        draw_prompt = prompt("draw") + "\n\n" + brief
        (trial / "draw.md").write_text(draw_prompt, encoding="utf-8")
        save(trial / "images.json", [str(p.relative_to(folder).as_posix()) for p in inputs])
        if args.prepare:
            print("本层任务", trial / "draw.md")
            return False

        print("  绘制", trial.name, flush=True)
        output = ask(trial, "draw", draw_prompt, inputs, args.model)
        if output["status"] == "blocked":
            raise RuntimeError(output["note"])
        if output["status"] == "research":
            result = output
        else:
            try:
                for name in ("draw.py", "observations.md", "object.png", "offset.json"):
                    file = trial / name
                    if not file.is_file() or file.is_symlink() or not file.stat().st_size:
                        raise ValueError(f"请生成 {name}。")
                plate = canvas_layer(trial, number == 1)
            except (OSError, ValueError, TypeError) as error:
                result = {"note": str(error), "queries": []}
            else:
                plate.save(trial / "layer.png")
                merged = composite(plan, paths, (spec["id"], plate))
                merged.save(trial / "step.png")
                review = prompt("review") + "\n\n" + brief + "\n本层完整物体图\n本步合成图"
                print("  检查单层和合成图", flush=True)
                result = ask(trial, "review", review,
                             inputs + [trial / "object.png", trial / "step.png"], args.model)
                if result["approved"]:
                    for path in paths.values():
                        check_lock(path.parent)
                    files = ["draw.py", "observations.md", "object.png", "offset.json",
                             "layer.png", "step.png"]
                    for name in files:
                        shutil.copyfile(trial / name, folder / name)
                    save(folder / "approved.json", {
                        "trial": trial.name, "review": result["note"], "sources": sources,
                        "sha256": {name: digest(folder / name) for name in files}
                    })
                    return True
        prior = trial
        feedback = result["note"]
        queries = result["queries"][:4] or queries
        save(trial / "next.json", {"note": feedback, "queries": queries, "refs": ref_count})
        print("  修订", feedback, flush=True)
    raise RuntimeError(f"{spec['name']} 尚未通过。保留了本层试画，重新运行将继续本层。")


def layer_dir(out, n, spec):
    return out / f"{n:02d}-{spec['id']}"


def setup(args):
    out = args.out.resolve()
    saved = out / "plan.json"
    if args.fork:
        if out.exists() or args.after is None:
            raise ValueError("--fork 需要 --after 和一个新的 --out 目录。")
        old = args.fork.resolve()
        if digest(old / "plan.json") != read(old / "plan.lock.json")["sha256"]:
            raise ValueError("源计划已变更。")
        plan = read(old / "plan.json")
        check_plan(plan)
        if not 0 <= args.after <= len(plan["layers"]):
            raise ValueError("--after 超出范围。")
        sources = [layer_dir(old, i, s) for i, s in enumerate(plan["layers"][:args.after], 1)]
        for folder in sources:
            check_lock(folder)
        out.mkdir(parents=True)
        for folder in sources:
            shutil.copytree(folder, out / folder.name)
    elif saved.exists():
        plan = read(saved)
        if args.plan and plan != read(args.plan):
            raise ValueError("本目录已有其他计划，请使用新的 --out。")
        if args.scene and (not (out / "scene.txt").exists() or
                           args.scene != (out / "scene.txt").read_text(encoding="utf-8")):
            raise ValueError("场景已改变，请使用新的 --out。")
        if read(out / "plan.lock.json")["sha256"] != digest(saved):
            raise ValueError("计划已变更，请使用新的 --out。")
        check_plan(plan)
        return out, plan
    else:
        out.mkdir(parents=True, exist_ok=True)
        if args.scene:
            (out / "scene.txt").write_text(args.scene, encoding="utf-8")
            plan = ask(out / "planning", "plan", prompt("plan") + "\n\n" + args.scene, [], args.model)
        else:
            plan = read(args.plan or ROOT / "plans" / "qiushui.json")
    check_plan(plan)
    save(saved, plan)
    save(out / "plan.lock.json", {"sha256": digest(saved)})
    return out, plan


def run(args):
    out, plan = setup(args)
    through = args.through or len(plan["layers"])
    if not 1 <= through <= len(plan["layers"]):
        raise ValueError("--through 超出计划。")
    paths = {}
    for i, layer in enumerate(plan["layers"][:through], 1):
        folder = layer_dir(out, i, layer)
        folder.mkdir(exist_ok=True)
        print(f"{i:02d} {layer['name']}", flush=True)
        if not (folder / "approved.json").is_file():
            if not paint_one(args, plan, layer, i, folder, paths):
                return
        check_lock(folder)
        paths[layer["id"]] = folder / "layer.png"
        print("  已锁定", folder.name, flush=True)
    name = "final.png" if through == len(plan["layers"]) else f"through-{through:02d}.png"
    shutil.copyfile(folder / "step.png", out / name)
    print(out / name)


def options(argv):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, required=True, help="新目录或上次的绘图目录")
    source = p.add_mutually_exclusive_group()
    source.add_argument("--plan", type=Path, help="指定 JSON 分层计划，默认秋水园")
    source.add_argument("--scene", help="由模型将文字描述转成分层计划")
    source.add_argument("--fork", type=Path, help="从已有作品另起版本")
    p.add_argument("--after", type=int, help="配合 --fork 复用已通过的前 N 层")
    p.add_argument("--through", type=int, help="画到第 N 步为止")
    p.add_argument("--prepare", action="store_true", help="为下一层搜图并写任务书，停在绘制前")
    p.add_argument("--refs", type=int, choices=range(1, 7))
    p.add_argument("--query", action="append", help="为下一层指定检索词，可重复使用")
    p.add_argument("--attempts", type=int, default=3, choices=range(1, 11))
    p.add_argument("--model", help="覆盖 Codex CLI 的默认模型")
    args = p.parse_args(argv)
    if args.through is not None and args.through < 1:
        p.error("--through 从 1 开始。")
    if args.after is not None and not args.fork:
        p.error("--after 需要同时提供 --fork。")
    return args


if __name__ == "__main__":
    run(options(sys.argv[1:]))
