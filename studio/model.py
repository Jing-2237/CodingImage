"""One non-interactive Codex call, with the actual image inputs and output saved."""
import json
import os
from pathlib import Path
import shutil
import subprocess


def schema(fields):
    return {"type": "object", "properties": fields, "additionalProperties": False,
            "required": list(fields)}


TEXT = {"type": "string"}
WORDS = {"type": "array", "items": TEXT}
LAYER = schema(dict(id=TEXT, name=TEXT, queries=WORDS, observe=TEXT,
                    paint=TEXT, depends_on=WORDS))
PLAN = schema(dict(title=TEXT, composition=TEXT, layers={"type": "array", "items": LAYER},
                   bottom_to_top=WORDS))
DRAW = schema(dict(status={"type": "string", "enum": ["drawn", "research", "blocked"]},
                   queries=WORDS, note=TEXT))
REVIEW = schema(dict(approved={"type": "boolean"}, queries=WORDS, note=TEXT))


def ask(directory: Path, stage: str, prompt: str, images, model=None):
    """Pass untrusted prose via stdin. Only the drawing call may write in its trial."""
    directory.mkdir(parents=True, exist_ok=True)
    spec = {"plan": PLAN, "draw": DRAW, "review": REVIEW}[stage]
    spec_path = directory / (stage + ".schema.json")
    answer = directory / (stage + ".json")
    spec_path.write_text(json.dumps(spec, indent=2), encoding="utf-8")
    (directory / (stage + ".md")).write_text(prompt, encoding="utf-8")
    binary = shutil.which("codex")
    if not binary:
        raise RuntimeError("未找到 Codex CLI。安装并运行 codex login，或用 --prepare 生成本层任务。")
    command = [binary, "exec", "--skip-git-repo-check", "--ephemeral",
               "--sandbox", "workspace-write" if stage == "draw" else "read-only",
               "--output-schema", spec_path.name, "-o", answer.name]
    if model:
        if not all(ch.isalnum() or ch in "._:/" or ch == "-" for ch in model):
            raise ValueError("模型名称包含无效字符。")
        command.extend(["--model", model])
    for img in images:
        command.extend(["--image", os.path.relpath(img, directory)])
    command.append("-")
    # An independent CLI process needs its own runtime, not a parent's desktop IPC.
    env = os.environ.copy()
    for name in ("CODEX_APP_RUNTIME_CLI_PATH", "CODEX_APP_TOOLS_PIPE_PATH",
                 "CODEX_MCP_PARENT_BINDING", "CODEX_MCP_PARENT_PID",
                 "CODEX_WINDOWS_REGISTERED_CORE", "CODEX_WINDOWS_SANDBOX_PACKAGE_FAMILY"):
        env.pop(name, None)
    subprocess.run(command, cwd=directory, input=prompt.encode("utf-8"), env=env, check=True)
    return json.loads(answer.read_text(encoding="utf-8"))
