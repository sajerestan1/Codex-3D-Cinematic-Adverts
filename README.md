# VideoExpress production guides

For a 3D cartoon ad, start with the [ad production guide](ads/README.md). In Codex, open this repository and say what you want to advertise. Attach the original video for a recreation or describe the offer for a new ad. Label any examples meant for visual style only.

To run the intake check yourself, use Python 3.10+ and install FFmpeg with ffprobe on your PATH for video inputs.

~~~sh
python ads/intake.py --brief "Advertise our free salon website review. Ask owners to email their URL."
python ads/intake.py "path/to/original.mp4" --style "path/to/look.mov"
~~~

The script creates a local production plan. It does not sign in, render, spend credits or publish. The guide covers the work after intake.

## Other workflows

- [OMAZ Music](OMAZ-MUSIC-VIDEO-AUTOMATION-WORKFLOW.md)
- [World history](stanley-sajer-world-history-workflow.md)
- [Release package](RELEASE_PACKAGE.md)
