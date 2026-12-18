---
name: broll-index
description: Catalog the user's own B-roll library so clips can be picked by meaning, and select B-roll for an edit. Use when the user adds B-roll footage, points at a folder or drive of clips, asks "what B-roll do I have for X", or when an edit plan needs a cutaway.
---

# /broll-index — the B-roll library

The library is `broll/` (put clips there, or link an external drive:
`ln -s "/Volumes/<Drive>/<folder>" broll/<name>`; on Windows, no links: list
extra folder paths such as `E:/Footage` at the top of `broll/INDEX.md` and scan them directly). The index is `broll/INDEX.md`.

## Index new clips

1. Scan — finds clips not yet in the index, makes a contact sheet for each, and
   appends a TODO entry:
   ```bash
   $PY scripts/broll_scan.py
   # Windows / extra drives: scan each listed folder into the same index
   $PY scripts/broll_scan.py "E:/Footage" --index broll/INDEX.md
   ```
2. For every entry with `description: TODO`, open its sheet
   (`broll/.sheets/<name>.png`, 6 frames across the clip) and fill in:
   - **description** — one sentence of what is literally on screen (subject,
     action, setting, camera move, lighting, time of day)
   - **tags** — 5–10 lowercase keywords (objects, place, mood, colour)
   - **good for** — the kinds of lines it could cover ("talking about focus /
     deep work", "establishing shot for a city vlog")
   Note anything unusable (shaky, out of focus, has a watermark or other people's faces).
3. Batch the work: read sheets in parallel, edit INDEX.md once per ~10 clips.
   For big libraries (100+ new clips) split the TODO list across parallel
   sub-agents, each returning finished entries for you to write.

## Pick B-roll for an edit

- Read `broll/INDEX.md` and match each B-roll beat in the plan by meaning
  (what the line is *about*), then check orientation and length fit.
- Look at the sheet again before committing, and use `contact_sheet.py --fps 2`
  on the chosen clip to pick a clean in/out point (no camera bump, no flash frame).
- Record the choice in `plan.md`: clip path, in, out, which line it covers.
- No good match → say so in the plan; don't force an unrelated clip.
