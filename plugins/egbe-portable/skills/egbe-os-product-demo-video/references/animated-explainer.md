# Animated explainer with a voice-over

Use this when the founder asks for an animated video instead of a recording:
a short for YouTube Shorts, Reels or TikTok, or a longer horizontal explainer.
Pictures of the product in it are redrawn, simplified mock-ups; real numbers
stay real and every one has a source. This file covers how to build and check
the video. What makes it work for its channel (hook, pacing, length, voice,
music, looping) comes from the project's channel method, for YouTube
`egbe-docs/playbooks/market-and-acquisition/channels/youtube.md`, and the
founder's decisions.

Egbe does not generate speech or render video. Work in the project workspace
with Node.js, Playwright's Chromium and ffmpeg. A voice-over needs a
text-to-speech provider account the founder controls; its key stays in the
project's ignored env file and is never printed.

## Files and versions

Keep each video in its own folder under `egbe-docs/marketing/packs/<video-id>/`:
the script, the voice text of each take (`vo_v1.txt`), the voice
(`v1_voice.mp3`) and its word timings (`v1_voice.words.json`), the scene file
(`motion.html`) and renders (`v1_preview.mp4`). Every output carries a version
prefix and is never overwritten: a fix makes the next version. Keep rendered
media out of Git when the repository should not hold it, and note where it is.

## 1. Voice

1. Write the voice text for the ear: one thought per sentence, numbers as
   words, no symbols, brackets or abbreviations the engine may spell out. Keep
   a short pronunciation list for product and tool names.
2. Get the founder's approval of the text and the cost before any paid
   generation. Paid speech is charged per character, re-takes included; an
   approved text is generated once.
3. Generate with word-level timestamps (the provider's "with timestamps" or
   alignment output) and save them as `[{"w": word, "s": start, "e": end}]`.
   They drive captions and scene timing.
4. Listen to the whole take. Regenerate a line only for a real defect (a
   misread word, a wrong stress), and record why.
5. Never speed up or time-stretch the voice afterwards: even a few percent
   makes a synthetic voice sound rough. Get pace from a tighter text or the
   provider's speed setting at generation.

A synthetic narrator never claims to be a human founder or customer with
personal experience.

## 2. Scenes as a web page

Build the picture as one HTML page that draws any moment on demand:

- The page sets its size on the root element (`1080x1920` for 9:16,
  `1920x1080` for 16:9) and uses the product's design system: its fonts (loaded
  locally), colours and components, so the video looks like the product.
- It reads the word timings, defines the total length and exposes one function
  `render(t)` that sets every element for time `t` in seconds. No CSS
  animations or timers: the same `t` always gives the same frame.
- Scenes start and end on words in the timings, so a new voice take moves the
  picture with it.
- Text stays out of the bottom ~11% and the right edge on 9:16 (the player's
  buttons), at most two lines per caption, readable at phone size.
- Do not scale a layer that holds text by fractions of a pixel over time: the
  text visibly jitters. Move with whole pixels or opacity.

## 3. Render and mux

1. Open the page in headless Chromium with Playwright at the page's size, wait
   for `document.fonts.ready`, stop on any page error, then for each frame call
   `render(frame / fps)` and pipe a screenshot into ffmpeg:
   `ffmpeg -f image2pipe -framerate 30 -i - -c:v libx264 -crf 18 -pix_fmt yuv420p silent.mp4`.
2. Before a full render, render 3-5 still frames (frame 0, the turn, the
   payoff) and look at them.
3. Mux the voice, padded or trimmed to the video length, with two-pass
   loudness normalisation to about -14 LUFS integrated and a true peak of at
   most -1.5 dBTP (`loudnorm` measure, then apply with the measured values),
   AAC 48 kHz, `-movflags +faststart`. Measure the result with `ebur128`.
4. Deliver MP4 (H.264 video, AAC audio). Other containers and codecs play
   badly in editors and previews.

When a Short should loop, end the voice on a line that leads into the first
and cross-fade the last ~0.4 s of the picture into frame 0; check that the last
frame and frame 0 differ no more than two neighbouring frames, and that the
audio wraps without a click. A video that does not loop holds its last frame.

A long horizontal video is easier to build as chapters (each its own voice and
page), joined with ffmpeg's concat and normalised once over the whole video.
Write the chapter start times as `0:00 Title` lines for the video description.

## 4. Check before showing the founder

- `ffprobe`: codec, size, frame rate and duration match the target; no black or
  frozen frames; the voice is not cut at the end.
- Frame 0 is the intended opening frame (not a blank or loading frame) and
  the voice starts where the script places it.
- Every number on screen matches its source and the voice.
- Captions match the voice and stay within the safe areas.
- Loudness is near the target; the loop seam (when looping) does not jump.
- The hook, pacing and ending meet the project's channel method.

Show the founder a version only after these pass, and keep a short note per
version of what changed and why. Music is used only when the method or the
founder calls for it and its licence allows business use.

## 5. Deliver

For upload to a video platform, deliver the MP4 and, when the platform takes a
custom thumbnail (a long YouTube video, for example), a still at the
platform's thumbnail size. For a video embedded on a page, follow "Verify and
deliver" in `SKILL.md`, poster and player checks included.
