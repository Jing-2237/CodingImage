"""从已锁定的八个图层导出可编辑原稿或展开的立体模型。"""

import argparse
import io
import json
import os
import xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import ZipFile

from PIL import Image

from build import SCENE, compose, file
from glb import model_bytes


def png(image):
    out = io.BytesIO()
    image.save(out, format="PNG")
    return out.getvalue()


def save_ora(picture, path):
    # 扩展素材的坐标以原画左上角为原点，可以为负数。
    from wide import world

    Path("wide").mkdir(exist_ok=True)
    offsets = {
        2: world(2, 473, 0, 499),
        4: world(4, 0, 0, 558),
        5: world(5, 725, 475, 0),
    }
    Path("wide/offset.json").write_text(json.dumps(offsets))
    root = ET.Element("image", w=str(picture.width), h=str(picture.height),
                      name=SCENE["title"], version="0.0.6")
    stack = ET.SubElement(root, "stack")
    for n in reversed(SCENE["bottom_to_top"]):
        x, y = offsets.get(n, (0, 0))
        title = SCENE["layers"][n - 1]["name"]
        ET.SubElement(stack, "layer", {
            "name": f"{n:02d}  {title}",
            "x": str(x), "y": str(y), "visibility": "visible",
            "opacity": "1.0", "composite-op": "svg:src-over",
            "src": f"data/{n:02d}.png",
        })
    small = picture.copy()
    small.thumbnail((256, 256), Image.Resampling.LANCZOS)
    with ZipFile(path, "w") as archive:
        archive.writestr("mimetype", b"image/openraster")
        archive.writestr("stack.xml", ET.tostring(root, encoding="utf-8", xml_declaration=True))
        archive.writestr("mergedimage.png", png(picture))
        archive.writestr("Thumbnails/thumbnail.png", png(small))
        for layer in SCENE["layers"]:
            n = layer["number"]
            src = Path("wide") / file(n).name if n in offsets else file(n)
            archive.write(src, f"data/{n:02d}.png")

    # 按 OpenRaster 栈和图层偏移重合成，核对画框内的每个像素。
    with ZipFile(path) as archive:
        check = Image.new("RGBA", picture.size)
        layers = ET.fromstring(archive.read("stack.xml")).findall("stack/layer")
        for layer in reversed(layers):
            data = io.BytesIO(archive.read(layer.get("src")))
            offset = (int(layer.get("x")), int(layer.get("y")))
            check.alpha_composite(Image.open(data), dest=offset)
        if check.tobytes() != picture.tobytes():
            raise ValueError("OpenRaster composite differs from the original.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="rendered scene directory")
    parser.add_argument("--ora", action="store_true", help="OpenRaster including off-canvas trees")
    parser.add_argument("--glb", action="store_true", help="GLB containing the eight original PNGs")
    args = parser.parse_args()
    if not (args.ora or args.glb):
        parser.error("Choose --ora, --glb or both.")
    os.chdir(args.folder)
    picture = compose(len(SCENE["layers"]))
    if args.glb:
        Path("qiushui-exploded.glb").write_bytes(model_bytes())
        print("Saved qiushui-exploded.glb")
    if args.ora:
        save_ora(picture, "qiushui-garden.ora")
        print("Saved qiushui-garden.ora")


if __name__ == "__main__":
    main()
