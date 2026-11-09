"""Synthetic CPU-only tests of assembly, clip joins, and LoRA slice mapping."""
import ast
from fractions import Fraction
from pathlib import Path
import re
import sys
import tempfile
import unittest
from unittest.mock import patch

import av
import numpy as np
import torch

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT))
import csglide_assemble as assembly
from csglide_join import CSGlideJoin


def make_clip(path, color, frames=6, mark=None):
    with av.open(str(path), "w") as out:
        if mark:
            out.metadata["description"] = mark
        stream = out.add_stream("ffv1", rate=24)
        stream.width = stream.height = 64
        stream.pix_fmt = "bgr0"
        for i in range(frames):
            frame = av.VideoFrame.from_ndarray(np.full((64, 64, 3), color, np.uint8), format="rgb24")
            frame.pts = i
            frame.time_base = Fraction(1, 24)
            for packet in stream.encode(frame):
                out.mux(packet)
        for packet in stream.encode():
            out.mux(packet)


class AssemblyTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="cglide-v149-tests-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.a, self.b = self.root / "first.mkv", self.root / "second.mkv"
        make_clip(self.a, 30)
        make_clip(self.b, 180, mark="[cglide-join] output=clip trim_prev=2 overlap=2 mode=early_cut")
        self.clips = [{"path": str(self.a), "linked": False, "frames": 6, "label": "One"},
                      {"path": str(self.b), "linked": True, "frames": 6, "overlap": 2, "label": "Two"}]

    def test_marked_assembly_keeps_exact_frame_order_and_trim(self):
        segs = assembly.plan(self.clips, log=lambda *_: None)
        self.assertEqual([s["keep"] for s in segs], [4, 6])
        frames = list(assembly.frames_of(segs, deep=False))
        self.assertEqual(len(frames), 10)
        np.testing.assert_allclose([frame[0] for frame in frames], [30] * 4 + [180] * 6, atol=1)

    def test_real_cpu_encode_of_assembled_synthetic_clips(self):
        result = assembly.assemble(self.clips, preset="H.264 (compatible)",
                                   out_dir=str(self.root), prefix="joined/film", log=lambda *_: None)
        self.assertEqual(result["frames"], 10)
        self.assertEqual(assembly.describe(result["path"])[0], 10)
        with av.open(result["path"]) as output:
            frames = list(output.decode(video=0))
        self.assertEqual(len(frames), 10)
        self.assertAlmostEqual(result["seconds"], 10 / 24)

    def test_unlinked_clips_are_whole_and_legacy_whole_film_resets_earlier_segments(self):
        self.clips[1]["linked"] = False
        self.assertEqual([s["keep"] for s in assembly.plan(self.clips, log=lambda *_: None)], [6, 6])
        with patch.object(assembly, "read_mark", side_effect=[None, {"output": "film", "trim_prev": 0}]):
            segs = assembly.plan(self.clips, log=lambda *_: None)
        self.assertEqual([s["path"] for s in segs], [str(self.b)])

    def test_audio_trims_and_silent_clips_keep_sample_placement(self):
        segs = [{"path": "a", "keep": 4}, {"path": "silent", "keep": 6}]
        audio = {"sample_rate": 48000, "waveform": torch.full((1, 2, 12000), .25)}
        with patch.object(assembly, "_load_audio", side_effect=[audio, None]):
            wave, rate = assembly.build_audio(segs, 24)
        self.assertEqual(rate, 48000)
        self.assertEqual(tuple(wave.shape), (2, 20000))
        self.assertTrue(torch.all(wave[:, :8000] == .25))
        self.assertEqual(wave[:, 8000:].count_nonzero().item(), 0)

    def test_inconsistent_canvas_size_is_refused_with_clip_details(self):
        with patch.object(assembly, "describe", side_effect=[(6, 64, 64, 24, ""), (6, 96, 64, 24, "")]):
            with self.assertRaisesRegex(ValueError, "different size"):
                assembly.plan(self.clips, log=lambda *_: None)


class ClipJoinTests(unittest.TestCase):
    def test_clip_images_match_film_join_and_hard_cut_audio_skip(self):
        join = CSGlideJoin()
        src = torch.linspace(0, .9, 10).reshape(10, 1, 1, 1).expand(10, 8, 8, 3)
        ext = torch.linspace(.7, .1, 6).reshape(6, 1, 1, 1).expand(6, 8, 8, 3)
        for mode in ["early_cut", "early_scurve", "hard_cut"]:
            with self.subTest(mode=mode):
                film = join._join_images(src, ext, 2, mode, 0, False)
                clip = join._clip_images(src[-2:], ext, 2, mode, 0, False)
                trim = join._trim_prev(2, mode)
                torch.testing.assert_close(torch.cat([src[:len(src)-trim], clip]), film)
        audio = {"sample_rate": 24000, "waveform": torch.arange(6000).float().repeat(1, 2, 1)}
        clipped = join._clip_audio(audio, 2, 4, 24, True)
        self.assertEqual(tuple(clipped["waveform"].shape), (1, 2, 4000))
        self.assertEqual(clipped["waveform"][0, 0, 0].item(), 2000)


class LoraMappingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tree = ast.parse((ROOT / "csglide_regen.py").read_text(encoding="utf-8"))
        funcs = [n for n in tree.body if isinstance(n, ast.FunctionDef)
                 and n.name in {"_comfy_name", "_pairs", "build_patch_sources"}]
        cls.env = {"re": re, "_QKV_RE": re.compile(r"^(.*)\.attn\.to_([qkv])$"),
                   "PARTS": (("refiner", 384), ("turbo", 128), ("sharp", 64))}
        exec(compile(ast.Module(body=funcs, type_ignores=[]), "actual_lora_mapping", "exec"), cls.env)

    def test_qkv_and_swiglu_patches_target_the_correct_fused_rows(self):
        sd = {}
        for root, rows in [("transformer_blocks.0.attn.to_k", 4), ("transformer_blocks.0.ff.net.0.proj", 8)]:
            sd[root + ".lora_A.weight"] = torch.ones(2, 3)
            sd[root + ".lora_B.weight"] = torch.arange(rows * 2).reshape(rows, 2).float()
        keys = {"diffusion_model.blocks.0.attn.qkv_proj.weight", "diffusion_model.blocks.0.mlp.fc1.weight"}
        groups, stats = self.env["build_patch_sources"](sd, keys, split=False)
        lora, targets = groups["all"]
        self.assertEqual([value[1] for value in targets.values()], [(0, 4, 4), (0, 4, 4), (0, 0, 4)])
        torch.testing.assert_close(lora["cglide_regen.1.lora_B.weight"], sd["transformer_blocks.0.ff.net.0.proj.lora_B.weight"][:4])
        self.assertFalse(stats["missing"])

    def test_merged_lora_rank_is_split_without_copying_weights(self):
        root = "transformer_blocks.0.attn.to_q"
        a, b = torch.ones(576, 3), torch.ones(4, 576)
        groups, _ = self.env["build_patch_sources"]({root+".lora_A.weight": a, root+".lora_B.weight": b},
                                                  {"diffusion_model.blocks.0.attn.qkv_proj.weight"})
        self.assertEqual(set(groups), {"refiner", "turbo", "sharp"})
        for group, rank in [("refiner", 384), ("turbo", 128), ("sharp", 64)]:
            tensor = next(value for key, value in groups[group][0].items() if key.endswith(".lora_A.weight"))
            self.assertEqual(tensor.shape[0], rank)
            self.assertEqual(tensor.untyped_storage().data_ptr(), a.untyped_storage().data_ptr())


if __name__ == "__main__":
    unittest.main()
