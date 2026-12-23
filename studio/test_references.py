"""离线检验参考图的来源、排序、去重和文件写入。"""
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image

if __package__:
    from . import references as refs
else:
    import references as refs


def pages(domain, **params):
    if domain == "commons.wikimedia.org":
        return [
            {"title": title, "imageinfo": [{
                "descriptionurl": f"https://commons.wikimedia.org/wiki/{title}",
                "thumburl": f"https://thumb.wikimedia.org/{title}",
            }]} for title in reversed(params["titles"].split("|"))
        ]
    return [{
        "pageimage": "Hill.jpg" if domain == "zh.wikipedia.org" else "Lake.jpg",
        "images": [{"title": "File:" + f} for f in
                   ("Map.jpg", "Overlook.svg", "Copy.jpg", "Pavilion.jpg")],
    }]


def image(url, max_bytes):
    colors = {"Hill.jpg": "red", "Lake.jpg": "green", "Copy.jpg": "red", "Pavilion.jpg": "blue"}
    data = io.BytesIO()
    Image.new("RGB", (1200, 600), colors[url.split(":")[-1]]).save(data, "JPEG")
    return data.getvalue()


class ReferenceTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        refs._picture.cache_clear()
        self.addCleanup(refs._picture.cache_clear)

    def test_sources_order_and_duplicates(self):
        with patch.object(refs, "_pages", pages), patch.object(refs, "_read", image):
            result = refs.search(["山", "Lake", "山"], self.root)
        self.assertEqual([r["title"] for r in result], ["Hill.jpg", "Lake.jpg", "Pavilion.jpg"])
        self.assertEqual(result[1]["query"], "Lake")
        self.assertEqual(len({r["sha256"] for r in result}), 3)
        for i, item in enumerate(result, start=1):
            self.assertEqual(item["path"], f"{i:02}.jpg")
            self.assertTrue(item["source"].startswith("https://commons.wikimedia.org/wiki/File:"))
            with Image.open(self.root / item["path"]) as pic:
                self.assertEqual((pic.format, pic.size), ("JPEG", (960, 480)))

    def test_detail_and_reuse(self):
        with patch.object(refs, "_pages", pages), patch.object(refs, "_read", side_effect=image) as read:
            for folder in ("first", "second", "first"):
                result = refs.search(["Garden::pavilion"], self.root / folder)
                self.assertEqual([r["title"] for r in result], ["Pavilion.jpg"])
            self.assertEqual(read.call_count, 1)
            (self.root / "first" / "01.jpg").write_bytes(b"different picture")
            with self.assertRaises(FileExistsError):
                refs.search(["Garden::pavilion"], self.root / "first")

    def test_no_results(self):
        with patch.object(refs, "_pages", return_value=[]):
            with self.assertRaisesRegex(RuntimeError, "未找到"):
                refs.search(["X"], self.root)
        with patch.object(refs, "_pages", side_effect=TimeoutError("timeout")):
            with self.assertRaisesRegex(RuntimeError, "timeout"):
                refs.search(["X"], self.root)
        with patch.object(refs, "_pages", pages), patch.object(refs, "_read", return_value=b"invalid"):
            with self.assertRaisesRegex(RuntimeError, "解码失败"):
                refs.search(["X"], self.root)
        self.assertEqual(list(self.root.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
