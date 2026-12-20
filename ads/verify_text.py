"""Read critical text from timed crops of the actual delivery file."""

from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unicodedata


def samples(checks, target):
    rows = checks["screen_text"]
    reason = checks.get("no_screen_text_reason", "")
    if not isinstance(rows, list) or not isinstance(reason, str):
        raise ValueError("screen_text must be a list and no_screen_text_reason a string.")
    if not rows:
        if len(reason.strip()) < 15:
            raise ValueError("List the screen text or document the text-free brief.")
        return []
    if reason.strip():
        raise ValueError("Remove no_screen_text_reason when testing visible copy.")
    result = []
    fps = float(Fraction(target["fps"]))
    for row in rows:
        text, box = row["text"], row["box"]
        start, end = row["start"], row["end"]
        if not isinstance(text, str) or not text.strip():
            raise ValueError("Enter the approved text for each screen check.")
        if not (isinstance(box, list) and len(box) == 4 and all(type(v) is int for v in box)):
            raise ValueError("Each box is [left, top, width, height] in whole pixels.")
        x, y, w, h = box
        if not (x >= 0 and y >= 0 and w > 0 and h > 0
                and x + w <= target["width"] and y + h <= target["height"]):
            raise ValueError(f"Crop for {text!r} is outside the picture.")
        if not (all(type(v) in (float, int) for v in [start, end])
                and 0 <= start < end <= target["seconds"]):
            raise ValueError(f"Check the visible time window for {text!r}.")
        first = math.ceil(start * fps - 1e-7)
        last = min(math.ceil(end * fps - 1e-7), round(target["seconds"] * fps)) - 1
        if last - first < 2:
            raise ValueError(f"Show {text!r} for at least three frames.")
        # First, middle and last frame, with additional samples for long holds.
        intervals = max(2, 2 * math.ceil((last - first) / (4 * fps)))
        for frame in sorted({round(first + (last - first) * n / intervals)
                             for n in range(intervals + 1)}):
            result.append((frame, box, text))
    return result


def recognise(folder, crops):
    if shutil.which("tesseract"):
        language = os.environ.get("AD_OCR_LANG", "eng")
        commands = [["tesseract", str(path), "stdout", "-l", language, "--psm", "7"]
                    for path in crops]
    elif os.name == "nt":
        language = os.environ.get("AD_OCR_LANG", "en-US")
        commands = [["powershell.exe", "-NoProfile", "-NonInteractive", "-File",
                     str(Path(__file__).with_name("read_windows.ps1").resolve()),
                     "-Folder", str(folder), "-Language", language]]
    else:
        raise ValueError("Install Tesseract OCR and the relevant language pack.")
    readings = []
    for command in commands:
        result = subprocess.run(command, capture_output=True, timeout=120)
        if result.returncode:
            raise ValueError("OCR failed. Check the language pack and local OCR setup. "
                             + result.stderr.decode(errors="replace")[-500:])
        raw = result.stdout.decode("utf-8-sig")
        readings.extend([raw] if command[0] == "tesseract" else json.loads(raw))
    return readings


def compare_readings(points, readings, fps):
    if len(points) != len(readings):
        raise ValueError("OCR failed to return every requested crop.")

    def clean(line):
        return " ".join(unicodedata.normalize("NFC", line).split())

    for (frame, _, expected), observed in zip(points, readings):
        if clean(expected) != clean(observed):
            raise ValueError(f"Screen mismatch at {frame / fps:.3f}s (frame {frame}). "
                             f"Expected {expected!r}, read {observed.strip()!r}. "
                             "Inspect the crop, spelling and any covering layers.")
    return len(points)


def verify_text(cut, checks, target):
    points = samples(checks, target)
    if not points:
        return 0
    fps = float(Fraction(target["fps"]))
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        crops = [folder / f"{n:08d}.png" for n in range(len(points))]

        def extract(item):
            (frame, (x, y, w, h), _), path = item
            # Seek just inside the preceding frame so FFmpeg selects the requested PTS.
            time = max(0, (frame - .1) / fps)
            result = subprocess.run(
                ["ffmpeg", "-v", "error", "-nostdin", "-ss", f"{time:.9f}",
                 "-protocol_whitelist", "file", "-threads", "2", "-i", str(cut.resolve()),
                 "-map", "0:v:0", "-frames:v", "1", "-vf", f"crop={w}:{h}:{x}:{y}:exact=1",
                 "-update", "1", str(path)], capture_output=True, timeout=90)
            if result.returncode or not path.is_file():
                raise ValueError(f"Could not extract frame {frame}. "
                                 + result.stderr.decode(errors="replace")[-400:])

        with ThreadPoolExecutor(max_workers=2) as pool:
            list(pool.map(extract, zip(points, crops)))
        return compare_readings(points, recognise(folder, crops), fps)
