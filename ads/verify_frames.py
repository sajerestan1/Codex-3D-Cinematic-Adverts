"""Evaluate the full FFmpeg frame scan, including single-frame blackouts."""
import re

VIDEO_FILTERS = "blackframe=amount=98:threshold=21,freezedetect=n=-55dB:d=3"


def verify_frames(log, progress, frames):
    decoded = re.findall(r"^frame=(\d+)$", progress, re.M)
    if not decoded or int(decoded[-1]) != frames:
        raise ValueError("Decoded frame count differs from target.")
    black = re.findall(r"frame:(\d+)\s+pblack:\d+.*?\bt:([\d.]+)", log)
    if black:
        frame, time = black[0]
        raise ValueError(f"{len(black)} near-black frame(s), starting at frame {frame} "
                         f"({time}s). Repair the gap or end the fade before full black.")
    if re.search(r"freeze_start: 0(?:\.0+)?\s*$", log, re.M) and "freeze_end:" not in log:
        raise ValueError("The entire picture is frozen. Check the motion render.")
    return [line.split("] ")[-1] for line in log.splitlines()
            if "freeze_start:" in line or "silence_start:" in line]
