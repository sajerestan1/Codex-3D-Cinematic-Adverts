import unittest
from pathlib import Path
from unittest.mock import patch
from intake import classify, inspect_video


class IntakeTests(unittest.TestCase):
    def test_original(self):
        self.assertEqual(classify([Path("a.mp4")], [], "new voice"), "recreate")

    def test_original_and_style(self):
        self.assertEqual(classify([Path("a.mp4")], [Path("b.mov")], ""), "recreate")

    def test_new(self):
        for styles in ([], [Path("look.mp4")]):
            self.assertEqual(classify([], styles, "Promote bookings"), "scratch")

    def test_conflicts(self):
        a, b = Path("a.mp4"), Path("b.mov")
        for args in [([], [], "", "auto"), ([], [b], "", "auto"),
                     ([a, b], [], "", "auto"), ([a], [a], "", "auto"),
                     ([a], [], "offer", "scratch"), ([], [], "offer", "recreate")]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                classify(*args)

    def test_missing_file(self):
        with self.assertRaises(ValueError):
            inspect_video(Path("missing-original.mp4"))

    @patch("intake.subprocess.run")
    def test_cover_art(self, run):
        run.return_value.stdout = b'{"streams":[{"codec_type":"audio"},{"codec_type":"video","disposition":{"attached_pic":1}}]}'
        with self.assertRaises(ValueError):
            inspect_video(Path(__file__))


if __name__ == "__main__":
    unittest.main()
