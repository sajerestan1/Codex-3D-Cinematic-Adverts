# Produce a cinematic 3D ad with VideoExpress and CloneVoice

Follow [the agent rules](../AGENTS.md) through delivery. The scripts run locally. The agent operates the two services and edits the downloaded media. A completed job includes the checked MP4.

## 1. Choose the starting point

Ask **“Would you like 16:9 landscape or 9:16 vertical?”** whenever the current brief leaves the choice open. Wait before generating anything. Use the user's explicit choice in intake, the image composition, every VideoExpress shot, the edit timeline and the final check. When both are requested, run two jobs. A reference clip can have a different ratio.

Try either request in Codex.

> Recreate the attached ad as a vertical 3D cartoon. Keep the offer and timing. Use the second video only for its lighting and animation quality. Give me the Mason Hartley preset in CloneVoice and a finished MP4.

> Make a 26-second landscape ad from scratch for a salon that takes online bookings. The customer needs a Saturday appointment. End with “Book your visit” and direct viewers to the link in our profile. Use warm cinematic 3D animation.

For manual intake, use Python 3.10+ and install FFmpeg with ffprobe on PATH for video inspection. Run from the repository root. Replace the sample paths with trusted local files.

| What arrived | Decision |
| --- | --- |
| One original, with or without a brief | Recreate. Preserve the message and start with the source timing. |
| Original plus style sample | Recreate the original. Study only the look and motion of the sample. |
| Brief alone or brief plus style samples | Start from scratch. Write a new story about the offer. |
| Several unlabeled clips | Ask which provides the message and which provide the look. |
| Requested original missing or unreadable | Recover it before proceeding. Never invent its content. |
| Only a style sample | Ask what the ad should sell and what viewers should do. |

~~~sh
python ads/intake.py "original.mp4" --aspect 16:9
python ads/intake.py "original.mp4" --style "lighting.mov" --aspect 9:16 --brief "Keep timing and replace the voice"
python ads/intake.py --aspect 16:9 --seconds 30 --brief "Sell weekday appointments to commuters"
python ads/intake.py --aspect 9:16 --style "lighting.mov" --brief "Create a new salon booking ad"
~~~

The helper checks actual media streams and prints the mode and a unique job folder under `ads/private/`. Open `intake.json` for filenames, dimensions, duration, audio presence and the brief. Follow `plan.md` and complete the storyboard, character reference and shot list in that folder. [Check local recognition support](#local-recognition-setup) before rendering. Frame rate is a fraction. Check displayed orientation for rotated footage.

Codex uses the request to identify each clip's purpose. The CLI uses the paths you give it. Mark each style sample with `--style`. Use `--mode recreate` to require a source or `--mode scratch` to prevent accidental recreation. For links, obtain an accessible local source before running the helper. Git ignores the private folder but does not encrypt it.

Use `--seconds` for the requested duration, including any number stated in the brief. The helper treats brief text as prose. Without this flag it uses the original length or a 26-second planning default for a fresh concept. Use `--fps` if the brief changes the default 24 fps. For an exact runtime, choose a rate at which that number of seconds is a whole number of frames. Other times round to the nearest frame.

Use `--voice "Preset Name"` for a different CloneVoice narrator. The default is Mason Hartley in US English. Use `--art supplied` for an existing master the user wants reused. Use `--audio supplied` for an authorized recording, `--audio ambient` for effects or music without speech, and `--audio silent` for an export without an audio track. Record the user's direction for those choices. If a previous worksheet has no target settings, run intake again with the original inputs and reuse approved assets.

## 2. Establish what the ad can promise

Follow [creative direction](../CREATIVE_DIRECTOR.md). Record the brand as spelled, intended buyer, offer and conditions, next action, destination, platform, language and target length. Ask only for missing facts that would change the result. Never invent business results, prices, testimonials, availability or contact details.

### When recreating

Watch the whole ad with sound. Note each cut. Transcribe the narration, then read the screen separately. Capture details the speaker omits, including email addresses, subject lines, disclaimers and the final button. Check every digit against the source. Identify which audio is licensed for reuse. When music and old narration share a track, mute that track before adding a replacement voice.

Write one row per beat in the worksheet. Describe what changes for the customer. Preserve the distinction between reaching a booking form and completing a real booking. If a separate sample shows a holiday scene, carry over the soft light, cloth detail and expressive eye movements. Leave the holiday plot and characters behind.

### When starting from scratch

Write one sentence in the customer's words. For example, “I know what I want, but I can’t find where to book.” Show what makes that difficult. Demonstrate the improvement and end with one action. Read the script aloud before setting shot lengths. For a 26-second spot, start with about 45–55 spoken words. Leave room for reactions and the final address.

A fictional website review campaign might use these lines.

> She was ready to book. But where was the button? On the old site, it took three taps to reach the booking screen. With the new homepage, it takes one. Email us your website link for a free review. We’ll send you three practical fixes.

Use that wording only when the offer and comparison are accurate. For another business, replace the problem, demonstration and offer together.

## 3. Plan the edit around a visible change

Use the [50-second BuildForge benchmark](../benchmarks/buildforge-after-closing.md) to compare continuity, pacing and legibility. The cast, proof, duration and offer come from the current brief.

For a shorter ad, cut secondary action first. Protect the proof and reading time. Complete one block per shot in `shot-list.md`, including the exact screen copy, voice cue and final in/out points. Time the edit to the downloaded performance.

## 4. Create full-size artwork in VideoExpress AI

Complete the [character sheet](../CHARACTER_CONSISTENCY.md) before animation. Use the image generation controls in [VideoExpress](https://app.videoexpress.ai/) for fresh art. Check the current tools, selected aspect and available allowance before generation. For supplied artwork, choose the approved files and log their origin. When generation is unavailable, recover access or report the blocker. Keep the master and each variation in the job folder.

1. Establish one hero portrait. Record the face, age, silhouette, hair, clothing texture, accessories, dominant hand, prop color and light direction. Aim for a full-resolution master in the delivery shape. Inspect at 100% and at phone size. Reject soft eyes, plastic-looking skin, distorted grips, unreadable silhouettes and invented logos.
2. Use the approved image as the reference for each new camera position. Compare the variants side by side before animation. Match location, weather and prop placement. Keep an unobstructed area for captions.
3. For **9:16**, stack the face, action and caption space vertically. For **16:9**, use the wider room to establish context, keep the actor and action on balanced thirds and cut close enough to read the device. Recompose for each shape. Avoid stretching, automatic center crops and blurred filler bars.
4. Make a separate front-facing screen plate. Preserve all corners, the thumb, case and matching light. Keep the display blank for compositing. Create product shots, attachments and background art separately. A landscape banner can sit inside a vertical phone screen.

**Example master frame**

> A cinematic 3D cartoon medium shot at table height. An adult homeowner with short black curls, a trimmed beard and expressive brown eyes studies a navy phone in his left hand. His right index finger hovers above the glass. He wears a rust waffle-knit sweater. Silver keys with a burgundy fob rest on the left of the walnut table, a steaming sage mug on the right. Amber pendant light models his face. Rain on a blue window gives his curls a cool rim. Show a natural grip, individual knit fibres and soft shadows. Keep the screen turned toward him, mouth closed, space below the action. No lettering.

**Example reverse angle**

> Reference the same homeowner and kitchen. Over his wrist, frame the phone square to the camera. Use the same sleeve and left hand. Keep each finger outside the black display. The walnut table, keys on the left and sage mug on the right fall softly out of focus. Show the complete device large enough for readable controls.

## 5. Animate in VideoExpress AI

Use the [motion and take selection guide](../VIDEOEXPRESS_DIRECTOR.md). These are the controls used for this project. If an option is missing, verify the current equivalent before submitting.

1. Open [VideoExpress](https://app.videoexpress.ai/). Use an empty project or a new project for this ad. Preserve existing edits.
2. Expand Media Library, choose Images and select Upload file → Add files. Choose the portrait, upload it and confirm its name and dimensions. Skip the upload if the same asset is already there.
3. Choose Create with AI → Create Video From Prompt. Select Landscape 16:9 or Vertical 9:16 to match intake. Under Use from Library, open Images, select the portrait and click Choose. Verify the preview.
4. Choose Image Type 3D. Put the motion instructions in Video and Audio Prompt. Leave public gallery sharing off. For separate narration, leave Lipsync HD and Narration Video off.
5. Under Advanced Mode, select Video Only (No Sound) and Manual Video Length. Use 10 seconds for each example shot. Disable automatic prompt enhancement when exact movement matters. For shorter clips, divide the action at a natural pause.
6. Confirm the settings and available allowance before clicking Create Video once. If a purchase or extra charge is needed, obtain approval first. Record the confirmation in the private worksheet. A receipt means the render is queued.
7. For the second shot, reselect the same approved frame if necessary. Replace the motion prompt and check duration and privacy again. Use a wider cut to make the change of pose intentional. For a seamless continuation, start from the previous ending frame instead.
8. Open Media Library → My Media → My AI Videos. Match each finished render by its prompt and preview. Download the original MP4 from the clip menu. Use distinct local filenames for each take. Inspect the downloaded files before relying on library duration labels.

**Problem shot**

> A tired homeowner hesitates over his navy phone. One continuous shot, gentle push in. He scans the screen, scrolls once, then holds his finger above the glass. His brows knit. He lowers the phone onto the table and releases it. The mug and keys stay still. Rain trails down the window. Preserve his face, curls and sweater. Silent performance, no text or cuts.

**Resolution shot**

> Return to the same approved frame. He taps once and his expression softens. He places the phone flat, releases it, picks up the sage mug by its handle and takes a small sip. The camera eases back. Preserve the amber light and blue window reflections. The keys stay put. Silent performance, no text or cuts.

Wait for every render to finish. Check the library before retrying a submission that timed out. Download original files and inspect the beginning, middle, end and every handoff at normal speed and frame by frame. Reject identity drift, extra fingers, sliding objects, unintended speech, abrupt cuts, watermarks and a static image standing in for action. Trim a faulty tail or regenerate only the affected beat with one simpler action. Check the new join. Keep foreground action animated through VideoExpress.

## 6. Direct the voice in CloneVoice AI

Use [voice direction](../CLONEVOICE_DIRECTOR.md) for pacing and pronunciation and [sound design](../SOUND_DESIGN.md) for the final mix.

1. Open [CloneVoice](https://app.clonevoice.ai/) and choose Create Audio. Give the take a unique job and version name. Verify the selected voice and language on screen. For an English ad with no other direction, use **Mason Hartley, US English**. This is a synthetic preset. A request for a human recording needs a recording or explicit permission to use a preset.
2. Write short spoken phrases. Keep exact approved wording and use a separate pronunciation spelling where needed. Test a line with the brand, numbers and the hardest phrase. Start at normal speed with a conversational delivery. Listen before committing to the pace.
3. Review the segments, generate, wait for completion and download the actual audio. Log voice, language, take ID, file and speed. Compare the whole audio with the intended script, including sentence endings. Watch for dropped words, unnatural pauses, invented lines and accent changes.
4. If rushed, try a slower performance and move pauses to actual picture changes. The fence ad used a slower take plus the complete “Then he hits Send” from the first take. Keep the best reading of each line, match levels and listen across every splice. If a script revision failed to save, check the downloaded words again.
5. Keep narration separate from music, effects and source audio. Mute original dialogue under replacement narration. Default to quiet scene sound and synchronized taps. Use music only when requested. Check for masking on a small speaker. Aim for a narrated mix near −16 LUFS integrated and at most −1 dBTP after AAC encoding. The benchmark measured −16 LUFS and −2.1 dBTP.

## 7. Build the interface and finish the edit

Composite real, editable text on the phone plate. Map the insert to the screen corners and track movement. Keep button positions consistent through the comparison. Animate taps, progressive typing and confirmation at the corresponding voice cues. Verify every state against the offer. Label fictional demos visibly.

Keep primary copy within the central 85% of the width, clear of platform controls. Put captions low, ideally one or two short lines on a soft contrast gradient. Check both the keyboard and bottom button at their closest approach to the captions. On the closing card use one prominent action and a high-contrast address. Hold the full contact information for at least one comfortable read aloud. A longer address needs more space and time.

Export each requested aspect in H.264 MP4, square pixels, constant target frame rate, yuv420p and 48 kHz AAC where audio was requested. Start all tracks at zero. For 50 seconds at 24 fps, export exactly 1,200 frames. Inspect the actual file after encoding.

## 8. Inspect and deliver

Replace `JOB` with the job path printed by intake. Keep the candidate and final copy at different paths. The agent completes the worksheets, runs the checks and repairs failures. Client footage and transcripts stay local.

### Local recognition setup

Use Python 3.10+ and FFmpeg with ffprobe, blackframe, freezedetect, silencedetect and ebur128. Check the installed filters with `ffmpeg -filters`. The scripts use the Python standard library. The following dependencies are specific to what the brief calls for.

- **Narration** requires FFmpeg with the whisper audio filter. Check `ffmpeg -h filter=whisper`. For English, save the [Whisper base English GGML model](https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-base.en.bin) as `ads/private/ggml-base.en.bin` or set the environment variable `AD_WHISPER_MODEL` to a trusted local model path. Use a multilingual model and set `speech_language` to the spoken language code for other languages. The filter runs on CPU. No transcription service receives the ad.
- **Screen copy** requires Tesseract on PATH with the right language data, or on Windows the included PowerShell helper and an installed Windows OCR language pack. Tesseract takes priority. The defaults are `eng` for Tesseract and `en-US` for Windows. Set `AD_OCR_LANG` for another language. If local policy prevents running the helper, use Tesseract. No need to weaken execution policy.

### Set the acceptance checks

Intake writes `JOB/checks.json`. The first inspection of an older job adds missing worksheets without replacing existing ones. Use the approved words and design before checking the export. This short example assumes a vertical eight-second ad.

~~~json
{
  "speech_language": "en",
  "script": "Send your photo. Your request is already waiting.",
  "screen_text": [
    {"text": "Send", "start": 2.0, "end": 3.5, "box": [400, 1164, 235, 88]},
    {"text": "Request received", "start": 4.0, "end": 7.8, "box": [120, 640, 840, 125]}
  ],
  "no_screen_text_reason": ""
}
~~~

- Use the exact spoken script. The checker ignores case and sentence punctuation, normalises curly apostrophes and accepts equivalent time separators. Write numbers as spoken or use the equivalent printed number after checking the sound. Do not copy detected errors into the script.
- Include each essential button, confirmation, price, destination, subject line and condition. Use one line per crop. Specify the first readable time and exclusive end in seconds. Each box is `[left, top, width, height]` in final output pixels. Include ascenders and descenders, keep adjacent labels out, and split a moving insert into separate stable intervals.
- The checker samples the first, middle and last frames of each window, with extra samples for long holds. It preserves case, punctuation and digits when comparing text. Review intervening frames, text size, contrast, safe areas and captions visually. An unlisted region cannot be checked automatically.
- If the approved brief has no readable text, use an empty `screen_text` list and explain why in `no_screen_text_reason`. Do not use this for OCR failures. Ambient and silent jobs omit the script and language fields.

### Check the actual file

~~~sh
python ads/finish.py JOB cut.mp4
~~~

Inspection decodes the complete MP4. It checks container, framing, frame count, timing, audio mode, sample rate, true peak and narrated loudness (−18 to −14 LUFS). A frame with at least 98% of luma values below 21 blocks delivery. Inspect the reported frame and remove gaps. The current standard also rejects fully black fades. Freezes and long silences require a written explanation for each flagged interval.

Screen mismatches give the time, expected words and OCR reading. Inspect the exact crop and overlay at that frame. Narrated cuts produce a private `heard-*.srt` file with estimated times. Listen to the original and the encoded mix at each difference. If recognition is mistaken, check the crop, language, written number form or local model. Never waive a mismatch or substitute the expected script for the detected words.

### Review and release

Open the printed `review-*.json`. A changed cut, intake or checks file needs a fresh review. Keep hashes and measurements intact.

- Under `sources`, add a row for each master frame, VideoExpress download and applicable voice take. Copy the row structure for additional sources. Supply real local files relative to the job folder or use absolute paths. Keyframes and motion sources need at least 720 pixels on the shorter side. Include actual image, render and audio IDs where requested. Keep raw downloads even when using trimmed extracts.
- Follow [the repair cycle](../SELF_REVIEW.md). Under `review`, record specific observations, action timings, interface, caption placement, exact offer and contact details. Explain each deliberate hold or pause.
- Complete `scorecard` using [the rubric](../templates/quality-scorecard.md). Enter integer points and distinct evidence for each applicable category. Leave the computed export row unchanged. Replace `unresolved_defects` with a list of issues. Set it to `[]` only after all issues have been resolved. A score below 95% blocks release.
- Re-export after a repair and repeat inspection and playback. The checks cannot authenticate a service ID, grade acting or hear a mispronounced name reliably. Report any blocker honestly.

~~~sh
python ads/finish.py JOB cut.mp4 --deliver outputs/ad.mp4
~~~

Delivery repeats the automated checks and verifies the review and source files before copying the checked bytes. Use a new filename for a revision. Give the user a working link, runtime, orientation, narrator and any limitations. Publishing requires its own instruction.

Run `python -m unittest discover -s ads -v` from the repository root to test the helpers without using production accounts or credits.
