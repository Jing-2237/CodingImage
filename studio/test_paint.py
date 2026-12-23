"""Exercise the state machine offline with small deterministic picture layers."""
import contextlib
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image

if __package__:
    from . import paint
else:
    import paint


class WorkflowTest(unittest.TestCase):
    def setUp(self):
        td = tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.root = Path(td.name)
        self.out = self.root / "first"
        self.plan = self.root / "demo.json"
        layers = [
            dict(id=key, name=key, queries=[key], observe="看边界", paint="画方块",
                 depends_on=["red"] if key == "blue" else [])
            for key in ("sky", "red", "blue")
        ]
        paint.save(self.plan, dict(title="叠放", composition="画布", layers=layers,
                                   bottom_to_top=["sky", "blue", "red"]))
        self.events = []
        self.retry = False
        for target, value in [("search", self.search), ("ask", self.ask), ("SIZE", (20, 12))]:
            patcher = patch.object(paint, target, value)
            patcher.start()
            self.addCleanup(patcher.stop)

    def search(self, queries, output, limit):
        self.events.append(("search", queries[0]))
        img = output / "ref.jpg"
        Image.new("RGB", (20, 12), "green").save(img)
        return [dict(path=img.name, title="test", query=queries[0], source="example",
                     sha256=paint.digest(img))]

    def ask(self, trial, stage, prompt, images, model):
        key = trial.parent.name.split("-")[1]
        self.events.append((stage, key))
        self.assertEqual(images[0].name, "ref.jpg")
        if key != "sky":
            self.assertEqual(images[1].name, "previous.png")
        if stage == "review":
            self.assertEqual([x.name for x in images[-2:]], ["object.png", "step.png"])
            if key == "red" and self.retry:
                self.retry = False
                return dict(approved=False, note="检查左边缘", queries=["new reference"])
            return dict(approved=True, note="边缘完整", queries=[])
        if key == "blue":
            self.assertTrue((trial / "inputs" / "red.png").is_file())
        if "new reference" in prompt:
            self.assertIn("检查左边缘", prompt)
            self.assertTrue((trial / "draw.py").exists())
        image = Image.new("RGBA", (20, 12), "white" if key == "sky" else None)
        if key == "red":
            image = Image.new("RGBA", (10, 6), "red")
        elif key == "blue":
            image.paste("blue", (1, 1, 16, 9))
        image.save(trial / "object.png")
        paint.save(trial / "offset.json", [-2, 0] if key == "red" else [0, 0])
        (trial / "draw.py").write_text("# example", encoding="utf-8")
        (trial / "observations.md").write_text("example", encoding="utf-8")
        return dict(status="drawn", queries=[], note="完成")

    def run_cli(self, *args, out=None):
        with contextlib.redirect_stdout(io.StringIO()):
            paint.run(paint.options(["--out", str(out or self.out), *map(str, args)]))

    def test_order_retry_offsets_and_resume(self):
        self.retry = True
        self.run_cli("--plan", self.plan, "--through", 2)
        self.assertEqual(self.events, [
            ("search","sky"), ("draw","sky"), ("review","sky"),
            ("search","red"), ("draw","red"), ("review","red"),
            ("search","new reference"), ("draw","red"), ("review","red")])
        self.events.clear()
        self.run_cli()
        self.assertEqual(self.events, [("search","blue"), ("draw","blue"), ("review","blue")])
        with Image.open(self.out / "final.png") as image:
            self.assertEqual(image.getpixel((1, 1)), (255, 0, 0, 255))
            self.assertEqual(image.getpixel((9, 1)), (0, 0, 255, 255))
        self.events.clear()
        self.run_cli()
        self.assertEqual(self.events, [])

    def test_fork_and_changed_layer(self):
        self.run_cli("--plan", self.plan, "--through", 2)
        alt = self.root / "alt"
        self.events.clear()
        self.run_cli("--fork", self.out, "--after", 1, "--query", "another", "--prepare", out=alt)
        self.assertEqual(self.events, [("search", "another")])
        self.assertTrue((alt / "01-sky" / "approved.json").exists())
        self.assertFalse((alt / "02-red" / "approved.json").exists())
        (alt / "01-sky" / "layer.png").write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "已确认文件"):
            self.run_cli(out=alt)
        self.run_cli("--through", 2)

    def test_rejected_layer_blocks_next_search(self):
        self.retry = True
        with self.assertRaisesRegex(RuntimeError, "尚未通过"):
            self.run_cli("--plan", self.plan, "--attempts", 1)
        self.assertNotIn(("search","blue"), self.events)
        self.assertFalse((self.out / "02-red" / "approved.json").exists())
        self.run_cli()
        self.assertTrue((self.out / "final.png").exists())

    def test_invalid_dependency(self):
        plan = paint.read(self.plan)
        plan["layers"][0]["depends_on"] = ["blue"]
        with self.assertRaises(ValueError):
            paint.check_plan(plan)

    def test_prepare_keeps_custom_reference_set(self):
        self.run_cli("--plan", self.plan, "--query", "mountain", "--refs", 2, "--prepare")
        self.run_cli("--through", 1)
        self.assertEqual(self.events, [("search", "mountain"), ("draw", "sky"), ("review", "sky")])


if __name__ == "__main__":
    unittest.main()
