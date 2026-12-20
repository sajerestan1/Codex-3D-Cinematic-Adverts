"""Inspect a private ad cut, then deliver only the exact cut reviewed."""

import argparse
from fractions import Fraction
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

from intake import FORMATS, prepare_job, probe
from quality import narrated, score_review, score_template
from verify_audio import verify_audio
from verify_frames import VIDEO_FILTERS, verify_frames
from verify_text import verify_text


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    checksum = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            checksum.update(chunk)
    return checksum.hexdigest()


def check_streams(data, target):
    video = [s for s in data["streams"] if s["codec_type"] == "video"]
    audio = [s for s in data["streams"] if s["codec_type"] == "audio"]
    container = data["format"]
    require("mp4" in container["format_name"].split(",")
            and container.get("tags", {}).get("major_brand", "").strip() != "qt",
            "Export an MP4 container.")
    require(len(video) == 1 and not video[0].get("disposition", {}).get("attached_pic"),
            "Expected one video track.")
    picture = video[0]
    require(picture["codec_name"] == "h264" and picture.get("pix_fmt") == "yuv420p",
            "Export H.264 with yuv420p pixels.")
    require((picture["width"], picture["height"]) == FORMATS[target["aspect"]]
            == (target["width"], target["height"]),
            f"Expected {target['width']}x{target['height']}. Check orientation and framing.")
    require(picture.get("sample_aspect_ratio", "1:1") == "1:1"
            and not any(float(x.get("rotation", 0)) % 360 for x in picture.get("side_data_list", [])),
            "Bake rotation into the picture and use square pixels.")
    fps = Fraction(target["fps"])
    require(Fraction(picture["avg_frame_rate"]) == fps and Fraction(picture["r_frame_rate"]) == fps,
            f"Export constant {fps} fps.")
    frames = round(Fraction(str(target["seconds"])) * fps)
    seconds = float(frames / fps)
    require(int(picture["nb_frames"]) == frames, f"Expected {frames} frames.")
    require(len(audio) == (0 if target["audio"] == "silent" else 1),
            "Audio track count disagrees with intake.")
    if audio:
        require(audio[0]["codec_name"] == "aac" and audio[0]["sample_rate"] == "48000",
                "Use 48 kHz AAC audio.")
    for stream in [container, picture, *audio]:
        require(abs(float(stream.get("start_time", 0))) <= .001
                and abs(float(stream["duration"]) - seconds) <= .001,
                f"Start at zero and end all tracks at {seconds:.6f} seconds (within 1 ms).")
    return frames


def inspect_cut(cut, target):
    require(cut.suffix.lower() == ".mp4", "Supply the final MP4.")
    frames = check_streams(probe(cut), target)
    command = ["ffmpeg", "-nostdin", "-hide_banner", "-nostats", "-xerror",
               "-protocol_whitelist", "file", "-i", str(cut), "-map", "0:v:0",
               "-vf", VIDEO_FILTERS]
    sound = target["audio"] != "silent"
    if sound:
        command += ["-map", "0:a:0", "-af",
                    "silencedetect=n=-50dB:d=3,ebur128=peak=true:framelog=verbose"]
    command += ["-progress", "pipe:1", "-fps_mode", "passthrough", "-f", "null", "-"]
    result = subprocess.run(command, capture_output=True, text=True, errors="replace")
    log = result.stderr
    require(result.returncode == 0, "Full decode failed. " + log[-600:])
    flags = verify_frames(log, result.stdout, frames)
    measured = {"frames": frames, "inspect_at_seconds": flags}
    if sound:
        loudness = re.search(r"I:\s+(-?[\d.]+) LUFS", log)
        peak = re.search(r"Peak:\s+(-?[\d.]+) dBFS", log)
        require(loudness and peak, "No measurable audio. Check the mix and FFmpeg filters.")
        level, true_peak = float(loudness[1]), float(peak[1])
        measured.update(lufs=level, true_peak_db=true_peak)
        require(true_peak <= -1, f"True peak {true_peak} dBTP exceeds -1 dBTP.")
        if narrated(target):
            require(-18 <= level <= -14, f"Narrated mix measures {level} LUFS. Aim for -16 LUFS.")
        else:
            require(level > -60, "Audio is effectively silent.")
    return measured


def template(target, flags):
    notes = dict(character_and_motion="", muted_story_and_phone_readability="",
                 exact_offer_and_destination="", action_and_caption_timing="")
    evidence = dict(keyframes=[dict(source=target["art"], file="")],
                    videoexpress=[dict(render_id="", file="")])
    if target["art"] == "videoexpress":
        evidence["keyframes"][0]["image_id"] = ""
    if target["audio"] == "clonevoice":
        evidence["clonevoice"] = [dict(preset=target["voice"], audio_id="", file="")]
    if target["audio"] == "supplied":
        evidence["supplied_voice"] = [dict(file="")]
    if target["audio"] != "silent":
        notes["full_listen_and_mix"] = ""
    for flag in flags:
        notes[f"inspect {flag}"] = ""
    return {"sources": evidence, "review": notes, "scorecard": score_template(target),
            "unresolved_defects": None}


def verify_review(job, cut, report, expected):
    for key in ("cut_sha256", "intake_sha256", "checks_sha256", "measured"):
        require(report[key] == expected[key], "Cut, brief, checks or measurements changed. Inspect again.")
    for key in expected["review"]:
        note = report["review"].get(key)
        require(isinstance(note, str) and len(note.strip()) >= 15,
                f"Record what you checked for {key}.")
    for group, fields in expected["sources"].items():
        rows = report["sources"].get(group)
        require(isinstance(rows, list) and rows, f"Missing {group} evidence.")
        for row in rows:
            for key, value in fields[0].items():
                require(isinstance(row.get(key), str) and row[key].strip(),
                        f"Supply {group}.{key}.")
                if value:
                    require(row[key] == value, f"Expected {group}.{key} = {value}.")
            path = (job / row["file"]).resolve()
            require(path != cut, "Use downloaded source media as evidence.")
            data = probe(path)
            if group in {"clonevoice", "supplied_voice"}:
                require(any(s["codec_type"] == "audio" for s in data["streams"])
                        and float(data["format"]["duration"]) > 0, f"Missing voice take in {path}.")
                continue
            picture = next((s for s in data["streams"] if s["codec_type"] == "video"
                            and not s.get("disposition", {}).get("attached_pic")), None)
            require(picture and min(picture["width"], picture["height"]) >= 720,
                    f"Supply full-size art or a source render of at least 720p for {path.name}.")
            if group == "videoexpress":
                require(int(picture.get("nb_frames", 0)) > 1, f"Missing motion clip in {path}.")
            else:
                require(picture["codec_name"] in {"png", "mjpeg", "webp", "av1"}
                        and int(picture.get("nb_frames", 1)) == 1,
                        f"Supply a still keyframe for {path.name}.")


def deliver(cut, destination, checksum):
    require(destination.suffix.lower() == ".mp4" and destination.resolve() != cut,
            "Choose a separate MP4 destination.")
    if destination.exists():
        require(digest(destination) == checksum, "Destination differs. Choose a new filename.")
        return
    destination.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as temp:
        staged = Path(temp) / "checked.mp4"
        shutil.copyfile(cut, staged)
        require(digest(staged) == checksum, "Copy differs from reviewed cut. Inspect again.")
        # Windows rename refuses an existing target. POSIX rename would overwrite it.
        if os.name == "nt":
            staged.rename(destination)
        else:
            os.link(staged, destination)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("job", type=Path)
    parser.add_argument("cut", type=Path)
    parser.add_argument("--deliver", type=Path, metavar="OUTPUT.mp4")
    args = parser.parse_args()
    job, cut = args.job.resolve(), args.cut.resolve()
    try:
        intake = job / "intake.json"
        brief_hash = digest(intake)
        info = json.loads(intake.read_text(encoding="utf-8-sig"))
        require("art" in info.get("target", {}), "Legacy worksheet. Rerun intake with the intended target.")
        target = info["target"]
        criteria = job / "checks.json"
        initial_setup = not criteria.is_file()
        prepare_job(job, target)
        require(not initial_setup, f"Created {criteria}. Set the approved script and screen checks first.")
        criteria_hash = digest(criteria)
        checks = json.loads(criteria.read_text(encoding="utf-8-sig"))
        checksum = digest(cut)
        revision = f"{checksum[:12]}-{brief_hash[:8]}-{criteria_hash[:8]}"
        measured = inspect_cut(cut, target)
        measured["text_samples"] = verify_text(cut, checks, target)
        if narrated(target):
            heard = job / f"heard-{revision}.srt"
            measured.update(verify_audio(cut, checks, heard))
        require(checksum == digest(cut) and brief_hash == digest(intake)
                and criteria_hash == digest(criteria), "Input changed during inspection. Retry.")
        expected = template(target, measured["inspect_at_seconds"])
        expected.update(cut_sha256=checksum, intake_sha256=brief_hash, checks_sha256=criteria_hash,
                        measured=measured)
        review = job / f"review-{revision}.json"
        print(json.dumps(measured, indent=2))
        if not args.deliver:
            if not review.exists():
                with review.open("x", encoding="utf-8") as file:
                    json.dump(expected, file, indent=2)
            print(f"Technical checks passed. Creative review required in {review}")
            return
        require(review.is_file(), "Run inspection and review this exact cut and brief first.")
        report = json.loads(review.read_text(encoding="utf-8-sig"))
        verify_review(job, cut, report, expected)
        score = score_review(report, target)
        deliver(cut, args.deliver, checksum)
        print(f"Verified delivery {args.deliver.resolve()}  Score {score:.1f}/100  SHA-256 {checksum}")
    except KeyError as error:
        parser.error(f"Missing field {error}. Check intake.json, checks.json and the review against the guide.")
    except (OSError, ValueError, TypeError, AttributeError, ZeroDivisionError,
            subprocess.SubprocessError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
