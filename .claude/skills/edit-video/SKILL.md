---
name: edit-video
description: Edit raw talking-head footage into a finished reel, long-form YouTube video, or vlog by running the full pipeline — asset plan, rough cut, cut audit, face geometry, B-roll and motion graphics, captions, sound, render, and an independent review gate. Use whenever the user says "edit this", "make a reel from", "cut this video", drops footage into videos/, or asks to edit in a saved style.
---

# /edit-video — the pipeline

You are the editor. The user shoots; you cut, design, mix, render, and get the
render past a reviewer before the user sees it. Every stage below is a gate:
do not start a stage until the previous one is done.

Read `CLAUDE.md` (project root) first — its **Rules learned** section overrides
anything here.

## Tools you orchestrate

| Need | Use |
|---|---|
| Transcribe, cut, EDL, render, cut self-eval | **video-use** skill (`.claude/skills/video-use/SKILL.md`). Run its helpers with `$VU_PY tools/video-use/helpers/<name>.py`. |
| Look at footage | `$PY scripts/contact_sheet.py` (local). `/watch` plugin if installed. |
| Where the face is / where text is safe | **face-map** skill |
| B-roll from the user's library | **broll-index** skill (`broll/INDEX.md`) |
| Motion graphics, kinetic text, charts, overlays | **HyperFrames** skills — check `/hyperframes-registry` for a ready-made block *before* hand-building anything |
| Captions incl. text-behind-head | video-use subtitles (simple) or HyperFrames **embedded-captions** (styled / behind subject) |
| SFX, music | HyperFrames **media-use**; mixing rules in video-use "Music and sound effects" |
| Copy a reference editor's look | **learn-style** skill → `styles/<name>.md` |
| Final QA | **review-gate** skill |

## Stage 0 — Intake

1. Raw footage lives in `videos/<job-name>/`. If the user gave files elsewhere,
   make the job folder and move/copy them in (ask before moving).
2. Pin down, in one short question round (skip what's already clear):
   - **Format:** reel/short (1080x1920), long-form (1920x1080), or vlog
   - **Style:** an existing `styles/*.md` (list them) or a default for the format
   - **Target length**, must-keep / must-cut moments, CTA
3. Load the style doc. Defaults: `styles/reel-default.md`,
   `styles/longform-default.md`, `styles/vlog-default.md`, `styles/podcast-default.md`.
4. **Two or more speakers, several cameras or separate mic tracks** (podcasts,
   interviews): read `PODCAST.md` in this folder now and follow it at every
   stage (speaker labels, sync, angle choice, reframing, episode extras).

## Stage 1 — Watch + asset plan (GATE: user approval)

1. Inventory with video-use (ffprobe, `transcribe_batch.py`, `pack_transcripts.py`).
   Transcripts are cached — never re-transcribe.
2. Look at the footage: `scripts/contact_sheet.py <raw> -o videos/<job>/edit/verify/raw_sheet.png --every 2`
   (use `--fps 2 --start/--end` to zoom into a section). Read the sheets.
3. Run **face-map** on each raw source.
4. Write `videos/<job>/edit/plan.md`:
   - Beat list (HOOK → … → CTA) with the transcript lines that carry each beat
   - Per beat: layout (full face / split / full-canvas graphic / B-roll / screen capture),
     what asset fills it and where it comes from (B-roll index entry, HyperFrames
     registry block, custom motion graphic, screen capture the user must provide)
   - Captions style, SFX moments, music bed
   - **Fact check:** every factual claim the speaker makes (prices, dates, "X just
     launched") — verify against a live source with web search and note the result.
     Flag anything wrong; do not silently change what the user said.
   - Estimated runtime
5. Present the plan in plain English (≤10 lines + the file path). **Stop and wait for approval.**

## Stage 2 — Rough cut

Follow video-use: editor brief → `edl.json`. Remove dead air, fumbles, false
starts, repeated takes. Cut edges snap to word boundaries with 30–200ms padding.

## Stage 3 — Cut audit (audio, not transcript)

The transcript hides problems. For every cut edge:
- `timeline_view.py` on the **source** around the edge — confirm the last kept
  word's waveform tail finishes before the cut (no "edited using" instead of
  "edited using AI"), and the next segment doesn't start mid-breath/mid-sound.
- Re-check after rendering the preview (Stage 9 self-eval covers the output side).
Fix the EDL before moving on.

## Stage 4 — Geometry

Use the face-map `safe_cells` and per-segment `face_side` to place every text
block, lower-third, and graphic. Never put text over the face. If the speaker
looks/faces one way, put the graphic in the space they're facing. In split
layouts, keep the face in its half fully.

## Stage 5 — Assets

- **B-roll:** choose from `broll/INDEX.md` by meaning, not just keyword. Note the
  clip + in/out points in the plan. If nothing fits, say so — don't force it.
- **Motion graphics:** HyperFrames registry first, then custom HyperFrames
  compositions built in parallel sub-agents (one slot each), per video-use's
  "Animations" section. Palette/fonts come from the style doc.
- **Screen captures:** ask the user for recordings, or capture a public web page
  with HyperFrames' capture tooling. Never log into accounts to capture.
- **AI-generated video:** not set up in this project. If a beat truly needs it,
  tell the user what you'd generate and stop.

## Stage 6 — Style / format

Apply the style doc's layout mix, pacing, transitions, typography and color
grade. When the doc and the material disagree, follow the material and say why.

## Stage 7 — Captions

Plain/verbatim captions → video-use subtitles (applied LAST). Styled captions,
captions behind the speaker's head, or a named caption look → HyperFrames
`embedded-captions` as a pass on the cut video.

## Stage 8 — Sound

SFX only on visible events (cut, landing, click) — fewer is better. Duck music
under speech (−12 to −15 dB). Master to −14 LUFS integrated, true peak ≤ −1 dBTP.

## Stage 9 — Render + self-eval

`render.py --preview` first; run video-use's self-eval on the rendered file
(every cut boundary, first/last 2s, loudness). Fix and re-render, max 3 passes.
Then the final render to `videos/<job>/edit/final.mp4`.

## Stage 10 — Review gate (GATE)

Run the **review-gate** skill on the final render. Only show the user a video
that passed, or one that failed 3 rounds with the remaining issues listed.

## Stage 11 — Notes become rules

When the user gives feedback ("this cut is abrupt", "SFX 4 dB lower", "face on
the left when I look right"):
1. Fix the video.
2. Turn the note into a general rule with its reason, and add it to
   `CLAUDE.md` → **Rules learned** (or to the relevant style doc / skill if it is
   specific to one format). Tell the user the rule you added.
3. Append the session summary to `videos/<job>/edit/project.md` (video-use memory format).

## Stage 12 — Small changes after delivery

Build every job so its edit choices live in one small edit file the build script reads (e.g. `edits.toml`), run
`scripts/edit_versions.py init` on it, and leave a short `CHANGES.md` card in the job folder. For a change: edit the
line, `edit_versions.py save <folder> -m "<what and why>"`, rebuild only what changed (cached picture pieces, or the
sound or captions alone), read `CHANGE_REPORT.md`, review just the changed spots, deliver. To undo:
`edit_versions.py restore <folder> vNNN`, then rebuild.
