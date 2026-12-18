# Style: podcast-default

Neutral starting point for video podcasts and interviews (2+ people). Setup
rewrites this into the user's own style file from their answers. Workflow
details (sync, speaker labels, reframing) are in
`.claude/skills/edit-video/PODCAST.md`.

## Formats
- Full episode: 1920x1080, 30 fps (or the source frame rate), full length
- Clips: 1080x1920, 30 fps, 30–90 s, one idea each

## Pacing
- Full episode: light cleanup. Cut long silences (> 1.5 s), false starts,
  off-topic setup; keep the pause before an answer
- Clips: tighter. Remove ums and repeats, breath gaps > 300 ms

## Framing
- Several cameras: speaker's camera after ~1.5 s of talking, wide shot for
  crosstalk and laughter, hold each angle ≥ 2 s
- One wide camera: gentle punch-ins on long answers only
- Clips: follow-the-speaker crop by default; stacked split for quick back-and-forth

## Captions
- Full episode: optional, simple, bottom, sentence case
- Clips: 1–3 words per chunk, bold sans, white with dark outline, centred
  in a face-free zone; on the seam in stacked layouts

## Graphics
- Name lower third the first time each person speaks (name + one line)
- Clip hook: the question as on-screen text if the answer needs it
- Animation level: none unless the user chose more

## Fonts
- One sans family. Mac: Helvetica Neue / SF. Windows: Segoe UI or Arial.
  Name the font explicitly in every caption build so nothing falls back.

## Colour
- Match cameras to each other first (white balance, exposure), then a mild
  neutral grade

## Sound
- Dialogue first: level each voice, light noise reduction only if needed
- No music under conversation by default; short sting on intro/outro if the user wants music
- Master −14 LUFS, true peak ≤ −1 dBTP (−16 LUFS is fine for full episodes)

## Episode extras
- YouTube chapters, 3 title options, description, 6 thumbnail candidates
