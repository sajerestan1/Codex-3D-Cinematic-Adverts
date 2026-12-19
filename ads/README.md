# Make a cinematic 3D cartoon ad with VideoExpress AI

Open this repo in Codex and describe the ad. Codex uses the instructions in [AGENTS.md](../AGENTS.md) to identify the job. The Python helper checks inputs and creates a worksheet. Production needs an editor and access to VideoExpress. GitHub does not monitor your downloads or start renders on its own.

## 1. Choose the starting point

Try either request in Codex.

> Recreate the attached ad as a vertical 3D cartoon. Keep the offer and timing. Use the second video only for its lighting and animation quality. Give me a natural synthetic voice and a finished MP4.

> Make a 26-second ad from scratch for a salon that takes online bookings. The customer needs a Saturday appointment. End with “Book your visit” and direct viewers to the link in our profile. Use warm cinematic 3D animation.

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
python ads/intake.py "original.mp4"
python ads/intake.py "original.mp4" --style "lighting.mov" --brief "Keep timing and replace the voice"
python ads/intake.py --brief "Sell weekday appointments to commuters"
python ads/intake.py --style "lighting.mov" --brief "Create a new salon booking ad"
~~~

The helper checks actual media streams and prints the mode and a unique job folder under `ads/private/`. Open `intake.json` for filenames, dimensions, duration, audio presence and the brief. Fill in `plan.md` as you go. Frame rate is a fraction. Check displayed orientation for rotated footage.

Codex uses the request to identify each clip's purpose. The CLI uses the paths you give it. Mark each style sample with `--style`. Use `--mode recreate` to require a source or `--mode scratch` to prevent accidental recreation. For links, obtain an accessible local source before running the helper. Git ignores the private folder but does not encrypt it.

## 2. Establish what the ad can promise

Record the brand as spelled, intended buyer, offer and conditions, next action, destination, platform, language and target length. Ask only for missing facts that would change the result. Never invent business results, prices, testimonials, availability or contact details.

### When recreating

Watch the whole ad with sound. Note each cut. Transcribe the narration, then read the screen separately. Capture details the speaker omits, including email addresses, subject lines, disclaimers and the final button. Check every digit against the source. Identify which audio is licensed for reuse. When music and old narration share a track, mute that track before adding a replacement voice.

Write one row per beat in the worksheet. Describe what changes for the customer. Preserve the distinction between reaching a booking form and completing a real booking. If a separate sample shows a holiday scene, carry over the soft light, cloth detail and expressive eye movements. Leave the holiday plot and characters behind.

### When starting from scratch

Write one sentence in the customer's words. For example, “I know what I want, but I can’t find where to book.” Show what makes that difficult. Demonstrate the improvement and end with one action. Read the script aloud before setting shot lengths. For a 26-second spot, start with about 45–55 spoken words. Leave room for reactions and the final address.

Example voice track for a fictional website review campaign:

> She was ready to book. But where was the button? On the old site, it took three taps to reach the booking screen. With the new homepage, it takes one. Email us your website link for a free review. We’ll send you three practical fixes.

Use that wording only when the offer and comparison are accurate. For another business, replace the problem, demonstration and offer together.

## 3. Plan the edit before generating clips

This example follows the salon ad. Adapt the timings to the recording. The character stays silent while the narrator speaks.

| Seconds | Picture and acting | Text and sound |
| --- | --- | --- |
| 0–4 | Customer leans toward her phone. Her finger hesitates. | “Ready to book.” Then “Where’s the button?” |
| 4–10 | Push closer as she searches. Show each step separately. | Highlight Learn more, View services, Book an appointment. Put a soft tap at each change, around 5.42, 6.90 and 8.38 seconds. |
| 10–15 | Cut wider. She spots the button and taps once. Her eyebrows relax. | Show the redesigned button, then “Booking screen” around 12.57 seconds. Label the fictional demo. |
| 15–20 | Hold the relieved smile while the camera pulls back. | Introduce the review offer and verified email. Show the subject as it is spoken. |
| 20–26 | Cut to a quiet end card. | Keep the email and subject readable while the narrator explains what the viewer receives. |

For a different duration, time the cuts to spoken phrases. Protect at least a few seconds for the destination. If a URL is long, remove competing copy before reducing its size.

## 4. Create the character and scene

Choose the character's features, clothing, prop, hand positions and environment. Record those details once. Reuse an approved portrait as the starting image for related shots. Leave space above the eyes for a small logo and keep vital action out of the caption area.

**Example still prompt**

> Vertical 9:16 frame from a theatrical 3D animated film. A Nigerian woman in her late twenties sits in a warm salon waiting area. Deep brown skin, expressive brown eyes, faint freckles, two textured curly puffs, small gold hoops, teal cable knit sweater. She holds a lavender phone upright in her left hand. Her right index finger hovers just above the unseen screen. Her eyebrows knit as she searches. Frame her face and both hands in a three-quarter medium close-up. Warm side light catches loose curls. Soft shadows, visible knit fibers, arched brass mirror, amber bottles, blurred leather chair and plants behind her. Natural proportions, readable silhouette, no text or logos.

Check where her eyes point, which side of the phone faces the viewer, whether the grip is plausible and whether both hands have the correct anatomy. Correct the still before rendering. If the screen must appear, make a separate front-facing insert and add accurate interface text in the editor.

## 5. Animate in VideoExpress AI

These are the controls used for this project. If an option is missing, verify the current equivalent before submitting.

1. Open [VideoExpress](https://app.videoexpress.ai/). Use an empty project or a new project for this ad. Preserve existing edits.
2. Expand Media Library, choose Images and select Upload file → Add files. Choose the portrait, upload it and confirm its name and dimensions. Skip the upload if the same asset is already there.
3. Choose Create with AI → Create Video From Prompt. Select Vertical 9:16. Under Use from Library, open Images, select the portrait and click Choose. Verify the preview.
4. Choose Image Type 3D. Put the motion instructions in Video and Audio Prompt. Leave public gallery sharing off. For separate narration, leave Lipsync HD and Narration Video off.
5. Under Advanced Mode, select Video Only (No Sound) and Manual Video Length. Use 10 seconds for each example shot. Disable automatic prompt enhancement when exact movement matters. For shorter clips, divide the action at a natural pause.
6. Confirm the settings and available allowance before clicking Create Video once. If a purchase or extra charge is needed, obtain approval first. Record the confirmation in the private worksheet. A receipt means the render is queued.
7. For the second shot, reselect the same approved frame if necessary. Replace the motion prompt and check duration and privacy again. Use a wider cut to make the change of pose intentional. For a seamless continuation, start from the previous ending frame instead.
8. Open Media Library → My Media → My AI Videos. Match each finished render by its prompt and preview. Download the original MP4 from the clip menu. Rename the local copies search.mp4 and relief.mp4. Inspect the downloaded files before relying on library duration labels.

**Search, 10 seconds**

> One uninterrupted vertical 3D cartoon shot. Push slowly toward the woman in the warm salon. She silently searches the lavender phone. Her gaze scans, she blinks and tilts her head. From second four she makes three small taps with her right index finger, pausing to read between each. She remains puzzled. The phone stays upright in her left hand with its back facing us. Keep both hands visible. Loose curls and earrings sway gently. Preserve her facial features, sweater texture and golden rim light. No dialogue, lettering, graphics or cuts.

**Relief, 10 seconds**

> Begin with the same woman studying her phone. She spots the button and taps once decisively. Her finger lifts away, eyebrows relax and her eyes brighten. She smiles, leans back and gives a small satisfied nod. The camera slowly widens to reveal the salon. Preserve her two hair puffs, hoop earrings, teal sweater, left-hand phone grip and warm lighting. No dialogue, lettering, graphics or cuts.

Review the first, middle and last frames, then watch at normal speed. If a finger melts into the phone or the face changes, shorten the action and regenerate only the affected shot. If the tap count differs, cut to an accurate interface insert. A generated gesture alone cannot prove a product claim.

## 6. Assemble the voice, graphics and final export

Use the approved voice recording or a natural synthetic narrator when authorized. Never describe a synthetic performance as human-recorded. Make separate takes for the hook, problem, solution, offer, subject and benefit. For this example, place them near 0.26, 4.25, 10.15, 15.10, 18.95 and 21.85 seconds. Listen for brand pronunciation and rushed syllables. Adjust pauses before speeding up speech.

In your editor, place search.mp4 at zero and relief.mp4 at ten seconds. Trim extra frames at the join. Add the final card from second 20 through 26. Put the voice on its own track, licensed or original music beneath it, and quiet click sounds at the visible button changes. Lower the music until every word is clear on a phone speaker.

Add the logo, button labels and contact information as editable overlays. For this look, use deep teal (#092F30), warm cream (#FFF4DC), peach (#FFBB78) and mint (#99E7C7). Pair a readable serif headline with a bold sans-serif address. Use a dark gradient behind lower text. Keep key text within the central 85% of the width and above platform controls. Check the destination character by character. Cut cleanly to the closing card so two email addresses never overlap.

Export vertical 1080 × 1920, H.264 MP4, 24 fps for these shots, AAC audio at 48 kHz. Keep working files separate from the delivery copy. Verify the export with these commands.

~~~sh
ffprobe -v error -show_entries stream=codec_name,width,height,avg_frame_rate,duration,sample_rate -of json final.mp4
ffmpeg -v error -i final.mp4 -f null -
~~~

Watch the exported file once muted and once with sound. Can a viewer identify the problem, improvement and next action without audio? Does narration agree with the visible demo? Look for duplicated titles, clipped hands, sudden pose changes, mispronunciations, black frames and missing audio. Confirm both streams reach the intended end. Deliver the MP4 and mention any unresolved differences. Keep publication separate from production.

## Check the detector

From the repository root run `python -m unittest discover -s ads -v`. The tests run locally without calling VideoExpress. For an end-to-end intake check, pass a real MP4 and verify the resulting intake.json against its known timing and audio.
