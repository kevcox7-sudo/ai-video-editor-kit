---
name: learn-style
description: Study a reference video the user likes (a URL or file) and write down its editing style — layout mix, pacing, captions, typography, colour, motion graphics, transitions, sound — as a reusable style doc in styles/. Use when the user says "learn this style", "edit like this creator", "copy this editing", or shares a reference video to match.
---

# /learn-style — turn a reference into a style doc

Goal: measure the edit, not describe it vaguely. The output is
`styles/<name>.md`, which `/edit-video` applies. Learn the *techniques*; never
reuse the reference's footage, logos, music or exact graphics.

## 1. Get the reference

- Local file → use it. URL → download to `references/<name>/` for personal
  study: `yt-dlp -f "bv*[height<=1080]+ba/b" -o "references/<name>/ref.%(ext)s" "<url>"`
  plus free captions if they exist: `yt-dlp --skip-download --write-auto-subs --sub-langs en --sub-format vtt -o "references/<name>/ref" "<url>"`.
- If the `/watch` plugin is installed you can use it instead (it handles URLs,
  captions and frames in one step).

## 2. Watch it at 2 frames per second

```bash
$PY scripts/contact_sheet.py references/<name>/ref.mp4 \
  -o references/<name>/sheets/sheet.png --fps 2 --cols 6 --width 320
```

Long videos: sample 3–4 representative minutes (`--start/--end`) at 2 fps rather
than the whole thing. Read **every** sheet. Get shot-change times with
`review_prep.py references/<name>/ref.mp4 -o references/<name>/scan` (no `--edl`
→ scene detection; `report.json` → `cuts_s`).

## 3. Measure

Classify every sampled frame and count. Report numbers, not adjectives:

- **Layout mix** — % full face, % split screen (which side the face is), % full
  canvas with no face (graphics / B-roll / screen recording), % other
- **Pacing** — average and median shot length (from `cuts_s`), cuts per minute,
  how long the hook is, words per minute (from the transcript)
- **Framing** — face size and position, punch-ins/zooms (when, how much), reframes at cuts?
- **Captions** — position, words per chunk, case, font feel (weight/serif/width),
  colours, highlight-word treatment, animation in/out
- **Typography & graphics** — title cards, lower-thirds, callouts, charts,
  arrows; their palette, corner radius, shadows, motion style
- **Transitions** — hard cut vs whip/zoom/fade; what accompanies them
- **Colour** — grade (warm/cool, contrast, saturation), background colours
- **Sound** — music presence, SFX density and where they land (infer from
  visual events and the transcript; you cannot hear — say so)
- **Structure** — hook → … → CTA, beat durations

## 4. Write `styles/<name>.md`

Use the same section headings as `styles/reel-default.md`. Include the measured
numbers, 3–6 "always" rules and 3–6 "never" rules, the frame timestamps that show
each signature move, and which HyperFrames registry blocks or caption styles come
closest. Show the user the summary (layout % + pacing + 3 signature moves) and
ask if anything is off before saving it as final.

## 5. Use it

`/edit-video` with "in the <name> style". After the first edit in a new style,
fold the user's notes back into the style doc.
