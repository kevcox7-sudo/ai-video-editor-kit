# Podcasts and interviews (2+ people)

Read this whenever a job has more than one speaker, more than one camera, or
separate mic tracks. It adds to the /edit-video stages; it doesn't replace them.
Default look: `styles/podcast-default.md` (or the user's own style file).

## 1. Intake (Stage 0)

Ask once, skipping what CLAUDE.md already says:
- How many people talk, and their names as they should appear on screen.
- Which files are which: wide camera, one camera per person, separate mic or
  per-person tracks (Riverside/Zoom "separate audio"), or one mixed file.
- Consent: everyone shown has agreed to clips being posted (CLAUDE.md records the
  user's answer). If a guest hasn't, don't make clips of them; ask the user.

Write `videos/<job>/edit/sources.md`: one line per file (role, person, length).

## 2. Transcribe once, with speaker labels

- Transcribe ONE audio source for the whole episode: the mixed/program audio, or
  the best single mic. Never transcribe each camera.
- Pass the speaker count: `transcribe.py <file> --num-speakers <N>`
  (add `--audio-track <n>` if the file has several audio tracks).
- **Cost check first.** Episode minutes × the plan's rate. Check what's left:
  `set -a; . tools/video-use/.env; set +a; curl -s -H "xi-api-key: $ELEVENLABS_API_KEY" https://api.elevenlabs.io/v1/user/subscription | $PY -c "import sys,json;d=json.load(sys.stdin);print(d.get('tier'),d.get('character_count'),'/',d.get('character_limit'),'credits used')"`
  If this episode may not fit what's left, or would go over the budget in
  CLAUDE.md, stop and tell the user before transcribing.
- Map labels to names: show the user one short quote for each of S0, S1, …
  and ask who it is. Save `videos/<job>/edit/speakers.json`
  (`{"S0": "Host name", "S1": "Guest name"}`). Check it against the per-person
  mic tracks if there are any: the louder track at a word is its speaker.

## 3. Sync several cameras / tracks

- Extract 16 kHz mono from each file (first 5 minutes is enough) and find each
  file's offset to the reference audio by cross-correlation (numpy). Save
  `videos/<job>/edit/sync.json` (`{"cam_a.mp4": 0.000, "cam_b.mp4": -1.237}`).
- Verify on a contact sheet at a hard sound (clap, laugh, a "p"/"t" word) for
  every camera. Off by more than 1 frame → fix before cutting.
- Audio always comes from the reference track. Camera changes are picture-only,
  so the sound never jumps.

## 4. Full episode (16:9)

- Cleanup per the user's level, but keep the conversation's rhythm: don't cut
  the natural pauses before an answer, and never cut inside a word.
- Angle choice when there are several cameras:
  - the speaker's camera once they've talked about 1.5 s;
  - the wide shot for crosstalk, laughter, both talking, and now and then
    (every 30–60 s) so it breathes;
  - a reaction shot of the listener only when the reaction is the point;
  - hold every angle at least 2 s; switch at a word boundary or pause.
- One wide camera only: run face-map with `--all-faces` and use gentle punch-ins
  (to about 130–150 %) on the speaker's `face_slots` position for long answers,
  per the user's zoom answer. Never re-frame so tight that the crop looks soft
  (stay ≥ 1080 px tall in the source).
- Name labels (lower thirds) the first time each person speaks, in a face-free
  zone, if the style has them.
- Deliverables besides `final.mp4`, in `videos/<job>/edit/episode/`:
  - `chapters.txt`: YouTube chapters (`00:00 Intro` first, at least 3, each
    ≥ 10 s, titles in the speakers' words);
  - `youtube.md`: 3 title options, a description (2–3 lines + chapters + guest
    links the user gives), and tags;
  - `thumbnails/`: 6 candidate frames (expressive, eyes open, both faces where
    possible) as one contact sheet for the user to pick.

## 5. Vertical clips from a horizontal podcast (9:16)

Run `scripts/face_map.py <wide> --all-faces` first. `face_slots` gives each
person's median face box by position (left / center / right).

Pick the layout from the user's style (ask if it says nothing):
- **Follow the speaker** (default for one main speaker per clip): a 9:16 crop
  centred on the active speaker's `face_slots` box, face in the upper third.
  Switch the crop when the speaker changes (from the speaker labels), hold each
  crop at least 1.5 s; for fast back-and-forth use the stacked layout for that
  stretch instead of whip-switching.
- **Stacked** (good for real conversation): two 1080×960 halves, one person
  each, speaker on top or fixed positions; captions on the seam between the halves.
- With a camera per person, use each person's own camera instead of cropping
  the wide shot (sharper).
- Captions and text: check face-map on the reframed output, not the source.
  With two faces on screen, text goes only where neither face is.
- Hooks: start on the line that makes sense without the question before it, or
  add the question as on-screen text. Never rewrite anyone's words.

## 6. Time and cost, roughly (tell the user before the first episode)

- Transcription: a few minutes per hour of audio, once per episode.
- Clip shortlist from a 1-hour episode: about 10–20 minutes.
- Each finished clip: about 20–60 minutes of editing and rendering,
  more with heavy animation. A full-episode render can take an hour or more on a laptop.
- Long episodes use more of the Claude plan's usage than short reels: if the
  user hits a usage limit, the work pauses until it resets, nothing is lost.
