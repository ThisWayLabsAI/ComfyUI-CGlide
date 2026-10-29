"""CPU checks of upstream audio decoding and workflow socket compatibility."""
import ast
from pathlib import Path
import tempfile
import types
import unittest
import wave

import av
import numpy as np
import torch

ROOT = Path(__file__).parents[1]
TREE = ast.parse((ROOT / "csglide_cast.py").read_text(encoding="utf-8"))


class AudioTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        functions = [n for n in TREE.body if isinstance(n, ast.FunctionDef)
                     and n.name in {"_frame_planar", "_load_audio"}]
        def fail_load(*_args, **_kwargs):
            raise OSError("force real PyAV fallback")
        cls.env = {"np": np, "torch": torch, "av": av,
                   "torchaudio": types.SimpleNamespace(load=fail_load),
                   "_resolve_asset": lambda ref: ref}
        exec(compile(ast.Module(body=functions, type_ignores=[]), "actual_audio", "exec"), cls.env)

    def test_stereo_wav_fallback_preserves_rate_channels_samples_and_trim(self):
        with tempfile.TemporaryDirectory() as directory:
            path = str(Path(directory) / "stereo.wav")
            signal = np.tile(np.array([[16384, -8192]], dtype=np.int16), (4800, 1))
            with wave.open(path, "wb") as out:
                out.setnchannels(2)
                out.setsampwidth(2)
                out.setframerate(48000)
                out.writeframes(signal.tobytes())
            audio = self.env["_load_audio"](path, 0.02, 0.08)
            self.assertEqual(audio["sample_rate"], 48000)
            self.assertEqual(tuple(audio["waveform"].shape), (1, 2, 2880))
            torch.testing.assert_close(audio["waveform"][0, 0], torch.full((2880,), 0.5))
            torch.testing.assert_close(audio["waveform"][0, 1], torch.full((2880,), -0.25))

    def test_real_pyav_packed_and_planar_formats_keep_channel_order_and_volume(self):
        for fmt, data, expected in [
            ("s16", np.array([[16384, -16384, 8192, -8192]], dtype=np.int16), [[.5, .25], [-.5, -.25]]),
            ("s32", np.array([[1073741824, -1073741824]], dtype=np.int32), [[.5], [-.5]]),
            ("u8", np.array([[128, 0, 192, 255]], dtype=np.uint8), [[0, .5], [-1, 127/128]]),
            ("fltp", np.array([[.2, .4], [-.3, -.6]], dtype=np.float32), [[.2, .4], [-.3, -.6]]),
        ]:
            with self.subTest(format=fmt):
                frame = av.AudioFrame.from_ndarray(data, format=fmt, layout="stereo")
                actual = self.env["_frame_planar"](frame)
                np.testing.assert_allclose(actual, expected, atol=1e-7)
                self.assertEqual(actual.dtype, np.float32)
                self.assertTrue(actual.flags.c_contiguous)


class WorkflowContractTests(unittest.TestCase):
    def test_save_latent_is_appended_after_all_existing_output_sockets(self):
        cls = next(n for n in TREE.body if isinstance(n, ast.ClassDef) and n.name == "CSGlideCast")
        assignments = {n.targets[0].id: n.value for n in cls.body if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name)}
        self.assertEqual(ast.literal_eval(assignments["RETURN_NAMES"]), (
            "latent", "overlap_frames", "source_video", "clip_name", "locked_audio",
            "positive", "positive_refine", "width", "height", "length", "seconds", "refine_multiplier", "save_latent"))
        self.assertEqual(len(ast.literal_eval(assignments["RETURN_TYPES"])), 13)

    def test_upscale_detection_distinguishes_hold_direct_upscaler_and_draft(self):
        functions = [n for n in TREE.body if isinstance(n, ast.FunctionDef) and n.name == "_upscale_workflow"]
        import re
        env = {"re": re, "UPHOLD_CLASS": "CSGlideUpscaleHoldCS"}
        exec(compile(ast.Module(body=functions, type_ignores=[]), "actual_guard", "exec"), env)
        guard = env["_upscale_workflow"]
        self.assertIsNone(guard(None, "1"))
        self.assertEqual(guard({"2": {"class_type": "CSGlideUpscaleHoldCS"}}, "1")[0], "hold")
        up = {"2": {"class_type": "LatentUpscale", "inputs": {"samples": ["1", 0]}}}
        self.assertEqual(guard(up, "1")[0], "up")
        self.assertIsNone(guard(up, "3"))


if __name__ == "__main__":
    unittest.main()
