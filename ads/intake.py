"""Classify a single local ad job and write a private production worksheet."""
import argparse
import json
import math
from pathlib import Path
import subprocess
from datetime import datetime
import tempfile


def inspect_video(path):
    if not path.is_file():
        raise ValueError(f"Cannot read source file {path}")
    if path.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp", ".gif", ".avif", ".bmp"}:
        raise ValueError("Use a video for intake. Supply still artwork separately.")
    try:
        result = subprocess.run(
            ["ffprobe", "-v", "error", "-protocol_whitelist", "file",
             "-show_streams", "-show_format", "-of", "json", str(path.resolve())],
            capture_output=True, timeout=30, check=True)
        data = json.loads(result.stdout)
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
    except FileNotFoundError as e:
        raise ValueError("Install ffprobe or put it on PATH.") from e
    except (OSError, subprocess.SubprocessError, KeyError, TypeError,
            StopIteration, ValueError) as e:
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", nargs="*", type=Path)
    parser.add_argument("--style", action="append", default=[], type=Path)
    parser.add_argument("--brief", default="")
    parser.add_argument("--mode", choices=["auto", "recreate", "scratch"], default="auto")
    args = parser.parse_args()
    try:
        mode = classify(args.source, args.style, args.brief, args.mode)
        source = inspect_video(args.source[0]) if args.source else None
        styles = [inspect_video(p) for p in args.style]
    except ValueError as e:
        parser.error(str(e))
    base = Path(__file__).resolve().parent / "private"
    base.mkdir(exist_ok=True)
    job = Path(tempfile.mkdtemp(prefix=datetime.now().strftime("%Y%m%d-"), dir=base))
    info = dict(mode=mode, brief=args.brief, original=source, style_only=styles)
    (job / "intake.json").write_text(json.dumps(info, indent=2), encoding="utf-8")
    task = ("Map the original voice, claims, cuts and titles to timestamps."
            if source else "Write one customer problem, one demonstration and one action.")
    duration = source["seconds"] if source else 26
    plan = f"""# Ad worksheet — {mode}

{task} Target {duration} seconds unless the brief overrides it.
Read intake.json for this job only. Use style clips only for visual direction.

- [ ] Verify audience, offer, proof, spelling, destination and audio rights.
- [ ] Record the hook, obstacle, solution and call to action below.
- [ ] Check the character frame and screen direction before rendering.
- [ ] Record each private VideoExpress render and downloaded filename.
- [ ] Mix voice, music and effects. Verify timing and all visible copy.
- [ ] Review the final vertical MP4 on a phone and check stream metadata.

| Time | Voice and sound | Character action | Exact overlay | Render file |
| --- | --- | --- | --- | --- |
| | | | | |
"""
    (job / "plan.md").write_text(plan, encoding="utf-8")
    print(mode, job)


if __name__ == "__main__":
    main()
