"""Classify a single local ad job and write a private production worksheet."""
import argparse
import json
import math
from fractions import Fraction
from pathlib import Path
import shutil
import subprocess
from datetime import datetime
import tempfile

from quality import check_sheet


def probe(path):
    if not path.is_file():
        raise ValueError(f"Cannot read media file {path}")
    try:
        result = subprocess.run(
            ["ffprobe", "-v", "error", "-protocol_whitelist", "file",
             "-show_streams", "-show_format", "-of", "json", str(path.resolve())],
            capture_output=True, timeout=30, check=True)
        return json.loads(result.stdout)
    except FileNotFoundError as e:
        raise ValueError("Install ffprobe or put it on PATH.") from e
    except (OSError, subprocess.SubprocessError, ValueError) as e:
        raise ValueError(f"Cannot inspect {path} with ffprobe") from e


def inspect_video(path):
    if path.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp", ".gif", ".avif", ".bmp"}:
        raise ValueError("Use a video for intake. Supply still artwork separately.")
    data = probe(path)
    try:
        streams = data["streams"]
        video = next(s for s in streams if s["codec_type"] == "video"
                     and not s.get("disposition", {}).get("attached_pic"))
        duration = float(video.get("duration") or data["format"]["duration"])
        if not math.isfinite(duration) or duration <= 0 or video.get("nb_frames") == "1":
            raise ValueError
        return dict(file=path.name, seconds=round(duration, 3),
                    width=video["width"], height=video["height"],
                    fps=video.get("avg_frame_rate"),
                    audio=any(s["codec_type"] == "audio" for s in streams))
    except (KeyError, TypeError, StopIteration, ValueError) as e:
        raise ValueError(f"Cannot verify a timed video stream in {path}") from e


def classify(sources, styles, brief, mode="auto"):
    if len(sources) > 1:
        raise ValueError("Choose one original. Mark visual references with --style.")
    if sources and sources[0].resolve() in {p.resolve() for p in styles}:
        raise ValueError("The same clip cannot have both roles.")
    if mode == "scratch" and sources:
        raise ValueError("For a new concept, label any example clip with --style.")
    if mode == "recreate" and not sources:
        raise ValueError("Recreation needs the original ad video.")
    if not sources and not brief.strip():
        raise ValueError("Supply the original ad or describe the new offer with --brief.")
    return "recreate" if sources else "scratch"


FORMATS = {"16:9": (1920, 1080), "9:16": (1080, 1920)}
FORMAT_QUESTION = "Would you like 16:9 landscape or 9:16 vertical?"


def choose_aspect(aspect):
    if aspect is None:
        try:
            aspect = input(FORMAT_QUESTION + " ").strip()
        except EOFError:
            aspect = ""
    if aspect not in FORMATS:
        raise ValueError(f"{FORMAT_QUESTION} Pass --aspect 16:9 or --aspect 9:16.")
    return aspect


def target_spec(seconds, aspect, fps, audio, voice, art="videoexpress"):
    if not math.isfinite(seconds) or seconds <= 0:
        raise ValueError("Use a positive number of seconds.")
    width, height = FORMATS[aspect]
    try:
        rate = Fraction(fps)
    except (ValueError, ZeroDivisionError) as e:
        raise ValueError("Use a frame rate such as 24 or 30000/1001.") from e
    if rate <= 0 or seconds * rate < 1:
        raise ValueError("Target needs at least one frame at a positive rate.")
    if audio == "clonevoice" and not voice.strip():
        raise ValueError("Name the CloneVoice preset.")
    return dict(seconds=seconds, aspect=aspect, width=width, height=height, fps=str(rate), art=art,
                audio=audio, voice=voice.strip() if audio == "clonevoice" else None)


def prepare_job(job, target):
    """Add missing worksheets to a new or existing job without replacing completed work."""
    root = Path(__file__).resolve().parent.parent / "templates"
    for name in ("storyboard", "character-reference", "shot-list", "quality-scorecard"):
        destination = job / f"{name}.md"
        if not destination.exists():
            shutil.copyfile(root / destination.name, destination)
    checks = job / "checks.json"
    if not checks.exists():
        with checks.open("x", encoding="utf-8") as file:
            json.dump(check_sheet(target), file, indent=2)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", nargs="*", type=Path)
    parser.add_argument("--style", action="append", default=[], type=Path)
    parser.add_argument("--brief", default="")
    parser.add_argument("--mode", choices=["auto", "recreate", "scratch"], default="auto")
    parser.add_argument("--seconds", type=float, help="Requested runtime, overriding source length")
    parser.add_argument("--aspect", choices=FORMATS, help=FORMAT_QUESTION)
    parser.add_argument("--art", choices=["videoexpress", "supplied"], default="videoexpress")
    parser.add_argument("--fps", default="24")
    parser.add_argument("--audio", choices=["clonevoice", "supplied", "ambient", "silent"],
                        default="clonevoice")
    parser.add_argument("--voice", default="Mason Hartley", help="CloneVoice preset")
    args = parser.parse_args()
    try:
        mode = classify(args.source, args.style, args.brief, args.mode)
        source = inspect_video(args.source[0]) if args.source else None
        styles = [inspect_video(p) for p in args.style]
        seconds = args.seconds if args.seconds is not None else (source["seconds"] if source else 26)
        target = target_spec(seconds, choose_aspect(args.aspect), args.fps, args.audio,
                             args.voice, args.art)
    except ValueError as e:
        parser.error(str(e))
    base = Path(__file__).resolve().parent / "private"
    base.mkdir(exist_ok=True)
    job = Path(tempfile.mkdtemp(prefix=datetime.now().strftime("%Y%m%d-"), dir=base))
    info = dict(mode=mode, brief=args.brief, original=source, style_only=styles, target=target)
    (job / "intake.json").write_text(json.dumps(info, indent=2), encoding="utf-8")
    prepare_job(job, target)
    task = ("Map the original voice, claims, cuts and titles to timestamps."
            if source else "Write one customer problem, one demonstration and one action.")
    plan = f"""# Ad worksheet — {mode}

{task}
Target {seconds:g} seconds, {target['aspect']} at {target['width']}x{target['height']}, {target['fps']} fps.
Art source {target['art']}. Audio {target['voice'] or target['audio']}.
Read intake.json for this job only. Use style clips only for visual direction.

- [ ] Verify audience, offer, proof, spelling, destination and audio rights.
- [ ] Complete storyboard.md and set the approved script and screen copy in checks.json.
- [ ] Compare the master, views and expressions in character-reference.md before animation.
- [ ] For narration, log CloneVoice preset, language, take ID and downloaded file. Listen word by word.
- [ ] Complete shot-list.md with VideoExpress IDs, downloads, in/out frames and any retakes.
- [ ] Check the full-size insert, tap timing, captions, sound mix and final address.
- [ ] Run ads/finish.py. Watch muted and with audio at phone size. Resolve flags and use quality-scorecard.md to score the review JSON.
- [ ] Run ads/finish.py with --deliver and give the user the verified MP4.

"""
    (job / "plan.md").write_text(plan, encoding="utf-8")
    print(mode, job)


if __name__ == "__main__":
    main()
