"""Compare a local, time-coded transcription of the encoded mix with the approved words."""

from difflib import SequenceMatcher
from pathlib import Path
import os
import re
import shutil
import subprocess
import tempfile
import unicodedata


def words(text):
    text = unicodedata.normalize("NFKC", text).casefold().replace("’", "'")
    # Keep both halves of a spoken time, whether Whisper prints 9.47 or 9:47.
    text = re.sub(r"(?<=\d)[.:](?=\d)", " ", text)
    return re.findall(r"[^\W_]+(?:'[^\W_]+)*", text)


def compare_transcript(script, srt):
    expected = words(script)
    if not expected:
        raise ValueError("Fill in the approved spoken script in checks.json.")
    heard, times = [], []
    for block in re.split(r"\n\s*\n", srt.strip().replace("\r", "")):
        lines = block.splitlines()
        if len(lines) < 3 or " --> " not in lines[1]:
            continue
        tokens = words(" ".join(lines[2:]))
        times.extend([lines[1]] * len(tokens))
        heard.extend(tokens)
    if not heard:
        raise ValueError("No speech recognised in the final mix. Check the narration and model.")
    problems = []
    for tag, a, b, i, j in SequenceMatcher(None, expected, heard, autojunk=False).get_opcodes():
        if tag != "equal":
            when = times[min(i, len(times) - 1)]
            problems.append(f"{when} expected {(' '.join(expected[a:b]))!r}, "
                            f"heard {(' '.join(heard[i:j]))!r}")
    if problems:
        raise ValueError("Narration differs. Listen at these times and check the transcript.\n"
                         + "\n".join(problems[:12]))
    return {"spoken_words": len(heard), "segments": len(set(times))}


def verify_audio(cut, checks, transcript_path):
    language = checks["speech_language"]
    if not isinstance(language, str) or not re.fullmatch("[a-z]{2,3}", language):
        raise ValueError("Use a short speech language code such as en.")
    script = checks["script"]
    if not isinstance(script, str) or not words(script):
        raise ValueError("Fill in the approved spoken script in checks.json.")
    default = Path(__file__).parent / "private" / "ggml-base.en.bin"
    model = Path(os.environ.get("AD_WHISPER_MODEL", default)).resolve()
    if not model.is_file():
        raise ValueError("Set AD_WHISPER_MODEL to a local GGML model. See ads/README.md.")
    if language != "en" and model.name.endswith(".en.bin"):
        raise ValueError("Select a multilingual Whisper model for this script.")
    # Run beside a temporary link to avoid filter quoting issues with Windows drive letters.
    with tempfile.TemporaryDirectory(dir=transcript_path.parent) as temp:
        local = Path(temp) / "model.bin"
        try:
            os.link(model, local)
        except OSError:
            shutil.copyfile(model, local)
        result = subprocess.run(
            ["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-protocol_whitelist", "file",
             "-i", str(cut.resolve()), "-map", "0:a:0", "-af",
             "aresample=16000,aformat=channel_layouts=mono,whisper=model=model.bin:"
             f"language={language}:use_gpu=false:queue=28:format=srt:destination=heard.srt",
             "-f", "null", "-"], cwd=temp, capture_output=True, timeout=1800)
        if result.returncode:
            raise ValueError("Check FFmpeg whisper support and the GGML model. "
                             + result.stderr.decode(errors="replace")[-600:])
        path = Path(temp) / "heard.srt"
        srt = path.read_text(encoding="utf-8-sig") if path.is_file() else ""
    transcript_path.write_text(srt, encoding="utf-8")
    return compare_transcript(script, srt)
