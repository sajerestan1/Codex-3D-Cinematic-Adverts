import copy
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from finish import main, template, verify_review
from intake import prepare_job, target_spec
from quality import check_sheet, score_review, score_template
from verify_audio import compare_transcript
from verify_frames import verify_frames
from verify_text import compare_readings, samples


def target(audio="clonevoice"):
    return target_spec(50, "9:16", "24", audio, "Mason Hartley")


def example_review(spec):
    rows = score_template(spec)
    for name, row in rows.items():
        if name != "technical_export":
            row.update(points=row["maximum"], evidence=f"Test fixture for {name} at 18 seconds")
    return dict(scorecard=rows, unresolved_defects=[])


class InspectionTests(unittest.TestCase):
    def test_one_black_frame_and_freeze(self):
        for log in ["[Parsed_blackframe] frame:36 pblack:100 pts:1 t:1.500 type:B",
                    "freeze_start: 0"]:
            with self.assertRaises(ValueError):
                verify_frames(log, "frame=96\n", 96)
        self.assertEqual(verify_frames("freeze_start: 35\nsilence_start: 41", "frame=96", 96),
                         ["freeze_start: 35", "silence_start: 41"])

    def test_no_voice_or_changed_line(self):
        srt = "1\n00:00:24,600 --> 00:00:25,480\nThen he hits Send.\n"
        self.assertEqual(compare_transcript("Then he hits ‘Send’!", srt)["spoken_words"], 4)
        for heard in ["", srt.replace("hits ", ""), srt.replace("Send", "Save"),
                      srt.replace("Then", "And then")]:
            with self.subTest(heard=heard), self.assertRaises(ValueError):
                compare_transcript("Then he hits Send.", heard)

    def test_time_and_contractions(self):
        srt = "0\r\n00:00:00,000 --> 00:00:03,000\r\nIt's 9.47\r\n"
        self.assertEqual(compare_transcript("It’s 9:47.", srt)["segments"], 1)
        with self.assertRaisesRegex(ValueError, "00:00:00"):
            compare_transcript("It's 9:48.", srt)

    def test_obscured_or_changed_text(self):
        row = dict(text="Send", start=1.5, end=2.5, box=[400, 1164, 235, 88])
        points = samples(dict(screen_text=[row]), target())
        self.assertEqual([p[0] for p in points], [36, 48, 59])
        self.assertEqual(compare_readings(points, ["Send\n"] * 3, 24), 3)
        for bad in ["", "SEND", "Send.", "Sent"]:
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, "frame 48"):
                compare_readings(points, ["Send", bad, "Send"], 24)
        with self.assertRaisesRegex(ValueError, "every"):
            compare_readings(points, ["Send"], 24)
        with self.assertRaises(ValueError):
            compare_readings([(0, [], "team@example.org")], ["team@exampleorg"], 24)

    def test_valid_boundaries_and_extra_samples(self):
        row = dict(text="Buy", start=40, end=50, box=[0, 0, 1080, 1920])
        points = samples(dict(screen_text=[row]), target())
        self.assertGreater(len(points), 3)
        self.assertEqual(points[-1][0], 1199)
        for changes in [dict(start=50), dict(start=-1), dict(end=51), dict(end=40.01),
                        dict(box=[0, 0, 1081, 100]), dict(box=[0, 0, 0, 1]), dict(text="")]:
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                samples(dict(screen_text=[{**row, **changes}]), target())

    def test_text_free_requires_reason(self):
        with self.assertRaises(ValueError):
            samples({"screen_text": []}, target())
        checks = dict(screen_text=[], no_screen_text_reason="Brand requested a wordless product loop.")
        self.assertEqual(samples(checks, target()), [])

    def test_job_creation_keeps_prior_work(self):
        with tempfile.TemporaryDirectory() as tmp:
            job = Path(tmp)
            prepare_job(job, target())
            self.assertEqual(json.loads((job / "checks.json").read_text()), check_sheet(target()))
            self.assertEqual(len(list(job.glob("*.md"))), 4)
            (job / "checks.json").write_text("approved")
            prepare_job(job, target())
            self.assertEqual((job / "checks.json").read_text(), "approved")

    def test_changed_criteria_do_not_carry_approval(self):
        draft = template(target(), [])
        draft.update(cut_sha256="same", intake_sha256="same", checks_sha256="old", measured={})
        for change in (dict(checks_sha256="new"), dict(measured={"text_samples": 22})):
            with self.assertRaisesRegex(ValueError, "changed"):
                verify_review(None, None, draft, {**draft, **change})


class ScoreTests(unittest.TestCase):
    def test_threshold_and_blocker(self):
        review = example_review(target())
        review["scorecard"]["animation"]["points"] = 10
        self.assertEqual(score_review(review, target()), 95)
        review["scorecard"]["animation"]["points"] = 9
        with self.assertRaisesRegex(ValueError, "below"):
            score_review(review, target())
        review = example_review(target())
        for defects in [None, ["CTA covered"], "none"]:
            with self.assertRaisesRegex(ValueError, "defects"):
                score_review({**review, "unresolved_defects": defects}, target())

    def test_categories_and_scales(self):
        for mode, maximum in [("clonevoice", 100), ("supplied", 100), ("ambient", 85), ("silent", 75)]:
            spec = target(mode)
            review = example_review(spec)
            self.assertEqual(sum(r["maximum"] for r in review["scorecard"].values()), maximum)
            self.assertEqual(score_review(review, spec), 100)
            self.assertEqual("script" in check_sheet(spec), mode in ("clonevoice", "supplied"))
        review["scorecard"]["animation"]["points"] -= 4
        with self.assertRaisesRegex(ValueError, "below"):
            score_review(review, spec)

    def test_invalid_or_duplicated_evidence_and_tampering(self):
        review = example_review(target())
        for key, changes in [
                ("voice", {"points": True}), ("animation", {"points": 16}),
                ("voice", {"evidence": "pass"}), ("image_quality", {"maximum": 30}),
                ("technical_export", {"points": 4}),
                ("voice", {"evidence": review["scorecard"]["animation"]["evidence"]})]:
            alternate = copy.deepcopy(review)
            alternate["scorecard"][key].update(changes)
            with self.subTest(key=key, changes=changes), self.assertRaises(ValueError):
                score_review(alternate, target())
        del review["scorecard"]["voice"]
        with self.assertRaises(ValueError):
            score_review(review, target())

    @patch("finish.verify_review")
    @patch("finish.verify_audio", return_value={"spoken_words": 5})
    @patch("finish.verify_text", return_value=3)
    @patch("finish.inspect_cut", return_value={"frames": 1200, "inspect_at_seconds": []})
    def test_delivery_reruns_checks_and_enforces_score(self, scan, read, listen, verify):
        with tempfile.TemporaryDirectory() as tmp, patch("sys.stdout", new=io.StringIO()), \
                patch("sys.stderr", new=io.StringIO()):
            job = Path(tmp)
            cut, out = job / "cut.mp4", job / "out.mp4"
            cut.write_bytes(b"test cut")
            (job / "intake.json").write_text(json.dumps({"target": target()}))
            args = ["finish.py", str(job), str(cut)]
            with patch("sys.argv", args):
                with self.assertRaises(SystemExit):
                    main()
                self.assertTrue((job / "checks.json").is_file())
                main()
            review = next(job.glob("review-*.json"))
            report = json.loads(review.read_text())
            report.update(example_review(target()))
            with patch("sys.argv", args + ["--deliver", str(out)]):
                report["scorecard"]["animation"]["points"] = 9
                review.write_text(json.dumps(report))
                with self.assertRaises(SystemExit):
                    main()
                self.assertFalse(out.exists())
                report["scorecard"]["animation"]["points"] = 10
                review.write_text(json.dumps(report))
                main()
                self.assertEqual(out.read_bytes(), cut.read_bytes())
                for check in [scan, read, listen]:
                    self.assertEqual(check.call_count, 3)


if __name__ == "__main__":
    unittest.main()
