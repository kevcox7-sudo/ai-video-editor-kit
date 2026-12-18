---
name: find-clips
description: Find the best standalone short clips inside a long video (podcast, livestream, long-form, talk) and turn the ones the user picks into finished reels. Use when the user drops in a long recording and says "pull clips from this", "find the best moments", "make shorts/reels out of this", or "how many clips can we get from this".
---

# /find-clips — one long video → several reels

The long video is transcribed **once**; every clip reuses that transcript. Each
picked clip then goes through the normal `/edit-video` pipeline as its own reel.

## 1. Intake + transcribe once

Podcasts and interviews: follow `.claude/skills/edit-video/PODCAST.md` §1–3
(speaker count and names, consent, cost check, `--num-speakers`, sync) before
looking for clips. Each candidate in the shortlist names who speaks in it, and
any guest who hasn't agreed to clips is left out.

- Long video in `videos/<job>/` (e.g. `videos/podcast-ep12/full.mp4`).
- Ask only what's unclear: how many clips (default: find 8–12 candidates),
  target length (default 30–60 s), format (default reel 1080x1920), style.
- Transcribe with video-use (`transcribe.py`, then `pack_transcripts.py`) into
  `videos/<job>/edit/`. Cached — never re-transcribe the same file.
- Visual context: `scripts/contact_sheet.py <video> -o videos/<job>/edit/verify/overview.png --every 15 --cols 6 --width 320`
  (long videos produce several numbered sheets). Read them so you know where
  screens, guests, B-roll or camera changes are.
- Run **face-map** on the source once (`--every 1.0` is enough for long files);
  every clip reuses it.

## 2. Find candidates

Read the whole `takes_packed.md`. A good clip:

- **Stands alone** — makes sense with zero context. Reject clips that lean on
  "like I said earlier", unexplained names/pronouns, or something only visible
  on a screen you can't show.
- **Hooks in the first 3 s** — a bold claim, a surprising number, a question, a
  conflict. If the best hook line sits a few seconds *into* the moment, note it:
  it can be moved to the front as a cold open (a common reel technique).
- **One idea, with a payoff** — ends on the punchline, conclusion or takeaway,
  not mid-thought.
- **Fits the length** — boundaries on sentence ends with a ≥ 400 ms pause; the
  rough cut will tighten it further, so a 75 s raw moment can become a 45 s reel.
- **Has value** — useful, surprising, funny, emotional, or contrarian.

Prefer variety (different topics/emotions) over five versions of the same point.
No overlapping time ranges unless the user asks.

## 3. Present the shortlist (GATE)

Write `videos/<job>/edit/clips.md`:

| # | Working title | Source in → out | Raw length | Hook (first line) | Why it works | Score /20 | Risks |
|---|---|---|---|---|---|---|---|

Score = hook + standalone + payoff + value, 1–5 each.

Never rewrite the speaker's words. A greeting opener ("Hey guys") suggests
a later-line cold open, which needs the user's OK.

Risks = needs context,
fact to check, weak ending, profanity, other people's faces/names, a screen
that must be shown. Fact-check claims that would be risky to post.

Show the user the top candidates (title, timecodes, hook, score) and ask which
to make. Offer to show a contact sheet of any candidate
(`contact_sheet.py <video> --start S --end E --every 2`) so they can judge it
visually. **Do not edit until they pick.**

## 4. Make the picked clips

Podcasts: each clip uses the vertical layout from PODCAST.md §5 (follow the
speaker or stacked), per the user's style.

For each picked clip `NN`:

- Work in `videos/<job>/edit/clips/clipNN/` (plan, edl, renders, review rounds).
- Run `/edit-video` Stages 1–10 against the **original long source**, with every
  EDL range inside the clip's in/out (plus the cold-open hook range if used).
  Don't extract a new file — that would force a paid re-transcription.
- Captions are almost always on for clips (most viewers watch muted).
- Default: one clip at a time, show it, apply notes, then the next — notes on
  clip 1 become rules that improve clips 2+. If the user wants them all at once,
  build them in parallel sub-agents, but warn that this uses a lot of Claude
  usage in one go.

## 5. Wrap up

- Finals land at `videos/<job>/edit/clips/clipNN/final.mp4`. Also copy them to
  `videos/<job>/edit/clips/finals/NN-<slug>.mp4` for easy uploading.
- Add a caption/description + 3–5 hashtags per clip to `clips.md` if the user wants them.
  Follow the caption preferences in `CLAUDE.md` → **About me** if there are any.
- Record in `clips.md` which candidates were made and which were skipped, so a
  later "make 3 more from that podcast" starts from the existing shortlist.
