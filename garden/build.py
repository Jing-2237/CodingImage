"""逐层试画、预览和确认。绘制顺序与合成顺序分别取自 scene.json。"""

import argparse
import hashlib
import importlib
import json
import os
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
SCENE = json.loads((HERE / "scene.json").read_text(encoding="utf-8"))
LAYERS = SCENE["layers"]
SIZE = tuple(SCENE["size"])
TRIAL = Path("trial.json")
DRAFT = Path("test.png")


def enter(out):
    """水面绘图函数按当前工作目录读取已确认的 layers/01.png 至 05.png。"""
    if out.resolve() == HERE:
        raise ValueError("Choose an output directory separate from the source.")
    (out / "layers").mkdir(exist_ok=True, parents=True)
    os.chdir(out)


def file(n):
    return Path("layers") / f"{n:02d}.png"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def checked(path, expected=None):
    if expected is None:
        expected = path.with_suffix(".sha256").read_text().strip()
    if sha(path) != expected:
        raise ValueError(f"Layer changed: {path}")
    with Image.open(path) as img:
        if img.size != SIZE or img.mode != "RGBA" or img.format != "PNG":
            raise ValueError(f"Expected a {SIZE} RGBA PNG: {path}")
        return img.copy()


def compose(n, draft=None):
    """把试画层插到最终位置。比如第 06 步的倒影会出现在第 02 步的岸林下。"""
    picture = Image.new("RGBA", SIZE)
    for step in SCENE["bottom_to_top"]:
        if step <= n:
            layer = draft if step == n and draft is not None else checked(file(step))
            picture.alpha_composite(layer)
    return picture


def run(n):
    if file(n).exists():
        raise FileExistsError(f"Already locked: {file(n)}")
    previous = compose(n - 1)
    module = importlib.import_module(LAYERS[n - 1]["id"])
    trial = module.draw(previous)
    if trial.mode != "RGBA" or trial.size != SIZE:
        raise ValueError(f"draw() must return an RGBA canvas of size {SIZE}")
    trial.save(DRAFT, compress_level=2)
    preview = compose(n, trial).convert("RGB")
    preview.resize((1120, 700), Image.Resampling.LANCZOS).save("preview.jpg", quality=94)
    TRIAL.write_text(json.dumps({"step": n, "draft": sha(DRAFT)}))


def lock(n, source, expected):
    """保留原始文件字节，同时保存本步累计画面。"""
    layer = checked(source, expected)
    picture = compose(n, layer)
    target = file(n)
    with target.open("xb") as output:
        output.write(source.read_bytes())
    target.with_suffix(".sha256").write_text(expected + "\n")
    picture.save(target.with_name(f"step{n:02d}.png"), compress_level=2)
    name = LAYERS[n - 1]["id"]
    with Path("record.txt").open("a", encoding="utf-8") as record:
        record.write(f"{n} {name} {expected}\n")
    if n == len(LAYERS):
        picture.convert("RGB").save("garden.png")
    print("LOCK", n, name, expected[:12], flush=True)


def approve():
    trial = json.loads(TRIAL.read_text())
    lock(trial["step"], DRAFT, trial["draft"])
    TRIAL.unlink()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=["approve", *(str(x["number"]) for x in LAYERS)])
    parser.add_argument("module", nargs="?", help="optional layer ID, e.g. valley")
    parser.add_argument("--out", type=Path, default=Path("studio"))
    args = parser.parse_args()
    if args.step == "approve":
        if args.module:
            parser.error("approve takes no module")
        enter(args.out)
        approve()
    else:
        n = int(args.step)
        name = LAYERS[n - 1]["id"]
        if args.module and args.module != name:
            parser.error(f"Step {n} uses {name}.")
        enter(args.out)
        run(n)
        print("Review test.png and preview.jpg in", Path.cwd())


if __name__ == "__main__":
    main()
