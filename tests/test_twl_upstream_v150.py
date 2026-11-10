"""CPU-only checks of new quality/progress and take-delete containment."""
import ast
import asyncio
import os
from pathlib import Path
import re
import tempfile
import sys
import types
import unittest

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT))
import csglide_assemble as assembly
import csglide_video_presets as presets


class QualityTests(unittest.TestCase):
    def test_levels_keep_the_tuned_default_and_do_not_mutate_presets(self):
        original = list(presets.PRESETS["H.264 (compatible)"]["args"])
        expected = {"max": 12, "high": 15, "medium": 19, "small": 23, "invalid": 15}
        for level, value in expected.items():
            args = presets.with_quality(original, "libx264", level)
            self.assertEqual(int(args[args.index("-crf") + 1]), value)
            self.assertEqual(original, presets.PRESETS["H.264 (compatible)"]["args"])
        self.assertEqual(presets.quality_value("av1_nvenc", 24, "small"), 34)
        self.assertEqual(presets.with_quality(["-c:v", "ffv1"], "ffv1", "max"), ["-c:v", "ffv1"])

    def test_encode_command_receives_requested_quality(self):
        cmd = presets.build_ffmpeg_cmd("H.264 (compatible)", 64, 64, 24, "fixture.mp4", quality="small")
        self.assertEqual(cmd[cmd.index("-crf") + 1], "23")

    def test_progress_stages_are_safe_when_the_consumer_fails(self):
        seen = []
        tick = assembly._Ticker(seen.append, [{"label": "One"}, {"label": "Two"}], 10)
        tick.stage("sound", done=0)
        tick(0, 4)
        tick(1, 10)
        self.assertEqual([m["stage"] for m in seen], ["sound", "frames", "frames"])
        self.assertEqual(seen[-1]["done"], 10)
        def fail(_message):
            raise RuntimeError("disconnected browser")
        tick.report = fail
        tick.stage("finishing")


class DeleteTakeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tree = ast.parse((ROOT / "csglide_cast.py").read_text(encoding="utf-8"))
        functions = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in {
            "_clean_origin", "_inside_dir", "_render_path", "_latest_for_clip", "safe_name", "clip_label"}]
        route = next(n for n in ast.walk(tree) if isinstance(n, ast.AsyncFunctionDef) and n.name == "_delete_take")
        route.decorator_list = []
        cls.env = {"os": os, "re": re, "asyncio": asyncio,
                   "_RENDER_EXT": (".mkv", ".mp4", ".mov", ".webm"),
                   "LATENT_SIDECAR": ".h3latent", "FULL_SIDECAR": ".h3full",
                   "_ILLEGAL": re.compile(r'[\x00-\x1f<>:"/\\|?*]+'),
                   "_WIN_RESERVED": {"CON", "PRN", "AUX", "NUL"},
                   "_web": types.SimpleNamespace(json_response=lambda data, status=200: (status, data))}
        exec(compile(ast.Module(body=functions+[route], type_ignores=[]), "actual_delete_take", "exec"), cls.env)

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="cglide-delete-test-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.env["folder_paths"] = types.SimpleNamespace(get_output_directory=lambda: str(self.root),
                                                        get_temp_directory=lambda: str(self.root / "temp"))
        self.clip = {"name": "One", "index": 1, "count": 2, "project": "Fixture"}
        label = self.env["clip_label"]({"clip": self.clip})
        self.path = self.root / (label + "_00001.mkv")
        self.path.parent.mkdir()
        self.path.write_bytes(b"old synthetic take")
        for ext in [".h3latent", ".h3full"]:
            self.path.with_suffix(ext).write_bytes(b"synthetic latent")
        self.unrelated = self.path.parent / "unrelated.mp4"
        self.unrelated.write_bytes(b"preserve")
        self.origin = {"name": self.path.name, "subfolder": "Fixture", "type": "output"}

    def request(self, origin=None, clip=None):
        data = {"take": origin or self.origin, "clip": self.clip if clip is None else clip}
        async def json_body():
            return data
        return asyncio.run(self.env["_delete_take"](types.SimpleNamespace(json=json_body)))

    def test_only_the_chosen_unused_take_and_its_sidecars_are_removed(self):
        status, data = self.request()
        self.assertEqual(status, 200)
        self.assertEqual(len(data["deleted"]), 3)
        self.assertFalse(self.path.exists())
        self.assertTrue(self.unrelated.exists())

    def test_current_draft_and_current_upscale_are_refused(self):
        for key in ["rec", "up"]:
            status, _ = self.request(clip=dict(self.clip, **{key: dict(self.origin)}))
            self.assertEqual(status, 403)
            self.assertTrue(self.path.exists())
            self.assertTrue(self.path.with_suffix(".h3full").exists())

    def test_other_files_projects_temp_and_traversal_are_refused(self):
        for origin in [dict(self.origin, name="unrelated.mp4"),
                       dict(self.origin, subfolder="Other"),
                       dict(self.origin, type="temp"),
                       dict(self.origin, subfolder="../Fixture"),
                       dict(self.origin, name="../../outside.mkv")]:
            status, _ = self.request(origin=origin)
            self.assertIn(status, [400, 403, 404])
            self.assertTrue(self.path.exists())
            self.assertTrue(self.unrelated.exists())


if __name__ == "__main__":
    unittest.main()
