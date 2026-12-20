# Codex 3D Cinematic Adverts

Create a finished 3D commercial from a brief or an original video. Use VideoExpress AI for new artwork and animation, CloneVoice AI for narration, and the local delivery check for the final MP4.

## How to use this

Open this repository in Codex, attach any source video or artwork and paste a prompt like one of these.

> Recreate the attached ad in 16:9 with VideoExpress AI. Keep the timing and offer. Use the second clip only for lighting and character style. Narrate with Mason Hartley in CloneVoice and deliver the checked MP4.

> Make a 50-second 3D cartoon ad for a fencing company. A homeowner needs a quote after closing. Show the photo upload and the confirmation on his phone. Use a US English voice, quiet rain and phone taps. Ask me for the format first.

If you leave out the format, the agent must ask **“Would you like 16:9 landscape or 9:16 vertical?”** Landscape is 1920 × 1080. Vertical is 1080 × 1920. A request for both gets two separately framed exports.

## What changed in version 2

Intake creates a private storyboard, character sheet, shot list, acceptance checks and scoring guide. The delivery tool scans every frame for blackouts, reads critical screen text at specified times and compares the final narration against the approved script. It requires a documented review with at least 95% of the available points and no open defects.

Start with the [quality standard](QUALITY_STANDARD.md) and [BuildForge example](benchmarks/buildforge-after-closing.md). The [creative brief](CREATIVE_DIRECTOR.md) and [character reference guide](CHARACTER_CONSISTENCY.md) set the direction. Use the [VideoExpress](VIDEOEXPRESS_DIRECTOR.md), [CloneVoice](CLONEVOICE_DIRECTOR.md) and [sound](SOUND_DESIGN.md) guides during production. Follow the [review and repair steps](SELF_REVIEW.md) before delivery.

## Production requirements

Every agent should read [AGENTS.md](AGENTS.md) and follow the [production guide](ads/README.md). The guide includes the after-hours fence ad benchmark, shot prompts, voice direction and troubleshooting. Use an account with access to [VideoExpress](https://app.videoexpress.ai/) and [CloneVoice](https://app.clonevoice.ai/), Python 3.10+ and FFmpeg with ffprobe on PATH. [Set up local recognition](ads/README.md#local-recognition-setup) for narration and screen copy before rendering.

Run these from the repository root. The first command prompts for framing. The second takes a choice already supplied by the user.

~~~sh
python ads/intake.py --brief "Show how a homeowner can request a quote after hours" --seconds 50
python ads/intake.py original.mp4 --style lighting.mov --aspect 16:9
~~~

The agent fills in the private worksheets and `checks.json`, operates the production tools, watches and listens to the edit, and checks the final file. Replace `JOB` with the printed job directory and `cut.mp4` with the edited export.

~~~sh
python ads/finish.py JOB cut.mp4
# Complete the review JSON printed by the inspection.
python ads/finish.py JOB cut.mp4 --deliver outputs/ad.mp4
~~~

The delivery command checks the media, source evidence and review for the exact cut. The agent must judge acting, continuity, pronunciation and readability. Keep the work private until the user authorizes publication.

## Other workflows

- [OMAZ Music](OMAZ-MUSIC-VIDEO-AUTOMATION-WORKFLOW.md)
- [World history](stanley-sajer-world-history-workflow.md)
- [Release package](RELEASE_PACKAGE.md)
