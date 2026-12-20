import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from finish import check_streams, deliver, digest, inspect_cut, template, verify_review
from intake import FORMAT_QUESTION, choose_aspect, target_spec


class ProductionTests(unittest.TestCase):
    def setUp(self):
        self.target = target_spec(50, "9:16", "24", "clonevoice", "Mason Hartley")
        self.picture = dict(codec_type="video", codec_name="h264", pix_fmt="yuv420p",
                            width=1080, height=1920, avg_frame_rate="24/1",
                            r_frame_rate="24/1", nb_frames="1200", duration="50")
        self.audio = dict(codec_type="audio", codec_name="aac", sample_rate="48000",
                          duration="50")
        self.data = dict(format=dict(format_name="mov,mp4", duration="50"),
                         streams=[self.picture, self.audio])

    @patch("builtins.input")
    def test_require_format_only_when_missing(self, ask):
        self.assertEqual(choose_aspect("9:16"), "9:16")
        ask.assert_not_called()
        ask.return_value = "16:9"
        self.assertEqual(choose_aspect(None), "16:9")
        ask.assert_called_once_with(FORMAT_QUESTION + " ")
        for answer in ["", "4:3", EOFError()]:
            ask.side_effect = [answer]
            with self.assertRaises(ValueError):
                choose_aspect(None)

    def test_landscape_and_vertical(self):
        self.assertEqual(check_streams(self.data, self.target), 1200)
        wide = target_spec(50, "16:9", "24", "clonevoice", "Mason Hartley")
        with self.assertRaises(ValueError):
            check_streams(self.data, wide)
        self.picture.update(width=1920, height=1080)
        self.assertEqual(check_streams(self.data, wide), 1200)

    def test_incomplete_or_wrong_export(self):
        for stream, field, value in [
                (self.picture, "nb_frames", "1199"), (self.audio, "duration", "49.6"),
                (self.picture, "side_data_list", [{"rotation": 90}]),
                (self.picture, "avg_frame_rate", "30"), (self.audio, "sample_rate", "44100")]:
            with self.subTest(field=field), patch.dict(stream, {field: value}):
                with self.assertRaises(ValueError):
                    check_streams(self.data, self.target)
        self.data["streams"].pop()
        with self.assertRaises(ValueError):
            check_streams(self.data, self.target)
        self.target["audio"] = "silent"
        self.assertEqual(check_streams(self.data, self.target), 1200)

    @patch("finish.probe")
    @patch("finish.subprocess.run")
    def test_decode_audio_and_flags(self, run, probe):
        probe.return_value = self.data
        result = run.return_value
        result.returncode = 0
        result.stdout = "frame=1200\nprogress=end\n"
        cut = Path("cut.mp4")
        for log in ["", "I: -25.0 LUFS Peak: -3.0 dBFS", "I: -16.0 LUFS Peak: -0.2 dBFS"]:
            result.stderr = log
            with self.assertRaises(ValueError):
                inspect_cut(cut, self.target)
        result.stderr = "freeze_start: 39\nI: -16.0 LUFS Peak: -2.1 dBFS"
        self.assertEqual(inspect_cut(cut, self.target)["inspect_at_seconds"], ["freeze_start: 39"])
        result.stdout = "frame=1199\n"
        with self.assertRaises(ValueError):
            inspect_cut(cut, self.target)

    def test_missing_review_and_source_and_stale_hash(self):
        expected = template(self.target, [])
        expected.update(cut_sha256="v2", intake_sha256="brief", checks_sha256="v1", measured={})
        report = template(self.target, [])
        report.update(cut_sha256="v1", intake_sha256="brief", checks_sha256="v1", measured={})
        with tempfile.TemporaryDirectory() as folder:
            job = Path(folder)
            cut = job / "cut.mp4"
            with self.assertRaisesRegex(ValueError, "changed"):
                verify_review(job, cut, report, expected)
            report["cut_sha256"] = "v2"
            with self.assertRaisesRegex(ValueError, "checked"):
                verify_review(job, cut, report, expected)
            report["review"] = {key: "Reviewed the last scene" for key in expected["review"]}
            report["sources"]["keyframes"][0].update(file="missing.png", image_id="test")
            with self.assertRaisesRegex(ValueError, "Cannot read media"):
                verify_review(job, cut, report, expected)

    def test_retry_and_overwrite_protection(self):
        with tempfile.TemporaryDirectory() as folder:
            cut, output = Path(folder) / "cut.mp4", Path(folder) / "out.mp4"
            cut.write_bytes(b"first")
            for _ in range(2):
                deliver(cut, output, digest(cut))
            cut.write_bytes(b"second")
            with self.assertRaises(ValueError):
                deliver(cut, output, digest(cut))
            self.assertEqual(output.read_bytes(), b"first")


if __name__ == "__main__":
    unittest.main()
