---
name: review-gate
description: Independent quality review of a rendered video by a DIFFERENT model than the one that edited it, before the user sees it. Use after every final render in /edit-video, or when the user asks to "review", "QA" or "check" a render.
---

# /review-gate — a second model grades the edit

A model grading its own work passes its own work. The reviewer must be a
different model and must not have the editor's reasoning — only the evidence.

## 1. Build the evidence pack

```bash
$PY scripts/review_prep.py videos/<job>/edit/final.mp4 \
  -o videos/<job>/edit/review/round<N> --edl videos/<job>/edit/edl.json
```

Produces `overview*.png` (frames across the video), `cuts*.png` (one row per
cut: 0.4s before | just after | 0.4s after) and `report.json` (duration check,
integrated loudness, true peak, cut times).

## 2. Spawn the reviewer

Use the `Agent` tool with a `model` override that is **not the model you are
running on** (e.g. if you run on Opus, use `sonnet`; if you run on Sonnet,
use `opus`; on a plan without a second model, use a fresh agent with no editing context). If a Gemini key is configured for `/watch`, you may additionally run
`/watch` with `--engine gemini` on the final file as a second opinion — Gemini
hears the audio, Claude reviewers cannot.

Prompt (self-contained — the reviewer has no context):

```
You are a senior video editor reviewing someone else's edit. Be harsh; your job
is to find problems, not to praise. Do NOT edit any files.

Format: <reel 1080x1920 | long-form 1920x1080 | vlog>. Intended style: <path to styles/*.md — read it>.
Plan: <path to plan.md — read it>. Evidence: <round dir> — read report.json and EVERY png in it.

Check:
- Cuts: flash frames, jump/mismatch, a frame of the wrong shot, awkward mid-gesture cuts
- Text: covers the face, cut off by frame edge, unreadable at phone size (<~40px on 1080 wide), typos, inside platform UI zones (reels: bottom 20%, right 12%)
- Graphics/B-roll: match what the plan says is being discussed at that time; on screen long enough to read
- Consistency with the style doc (layout mix, fonts, colours, captions)
- Audio numbers: integrated loudness target -14 LUFS (±1), true peak ≤ -1 dBTP; duration_ok must be true
- First 2 seconds: is there a real hook on screen?

Return exactly:
VERDICT: PASS or FAIL
ISSUES: numbered, most severe first — timecode, what's wrong, evidence (which sheet/tile), the fix
TOP FIXES: the 3–5 changes that matter most
```

## 3. Act on the verdict

- **FAIL** → fix the issues (editor's judgment: reject a note only with a stated
  reason), re-render, rebuild the pack as `round<N+1>`, and spawn a **fresh**
  reviewer. Maximum **3 rounds**.
- **PASS** → present the video to the user with a 2–3 line summary of what the
  reviewer checked and anything it flagged as minor.
- Still failing after 3 rounds → show the user the video *and* the open issues.
  Never loop forever, never hide a FAIL.

Save each round's verdict to `videos/<job>/edit/review/round<N>/verdict.md`.
Any issue that recurs across jobs becomes a rule in `CLAUDE.md` → Rules learned.

## Limits

Claude reviewers can't hear. They judge audio only from the loudness numbers and
from cut sheets/waveforms. Say this to the user; ask them to listen for pops,
clipped words and SFX balance.
