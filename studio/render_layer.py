"""Run in a single trial directory. Only the current model session runs this file."""
import json
from pathlib import Path

from PIL import Image
from draw import draw


def main():
    previous = Image.open("previous.png").convert("RGBA")
    layers = {p.stem: Image.open(p).convert("RGBA") for p in Path("inputs").glob("*.png")}
    result = draw(previous, layers)
    if isinstance(result, tuple):
        image, offset = result
    else:
        image, offset = result, (0, 0)
        if image.size != previous.size:
            raise ValueError("扩展画布须返回 (image, (x, y))。")
    if image.mode != "RGBA" or not image.getbbox():
        raise ValueError("返回有内容的 RGBA 图层。")
    image.save("object.png")
    Path("offset.json").write_text(json.dumps(offset), encoding="utf-8")


if __name__ == "__main__":
    main()
