---
name: face-map
description: Find where the speaker's face is in a video over time and which screen zones are safe for captions, text and graphics. Use before placing any overlay, caption or motion graphic on talking-head footage, or when the user says text is covering their face.
---

# /face-map — frame geometry

```bash
$PY scripts/face_map.py <video> -o videos/<job>/edit/face_map_<source>.json --every 0.5
```

Output (JSON):
- `orientation` — vertical / horizontal / square
- `overall` — `face_side` (left/center/right), `median_face` and `face_union`
  boxes as `[x0, y0, x1, y1]` fractions of the frame, `safe_cells` / `unsafe_cells`
  on a 3x3 grid (top-left … bottom-right). Cells under the face are unsafe too (body).
- `segments` — the same summary per 5s window, for footage where the speaker moves
- `samples` — raw per-sample boxes

Two or more people in frame (podcasts, interviews): add `--all-faces`. Every
face then counts for `unsafe_cells`, and `overall.face_slots` gives each
person's median face box by position (`left` / `center` / `right`) for
reframing vertical clips (see `.claude/skills/edit-video/PODCAST.md` §5).

## How to use it

- Place text/graphics only in `safe_cells` for that segment. Prefer the cell on
  the side the speaker is facing.
- Convert fractions to pixels: `x_px = x * width`. Keep ≥ 6% margin from the face box.
- Vertical reels: platform UI covers the bottom ~20% and right edge — keep key
  text out of `bottom-*` cells and away from the right 12% even if they are "safe".
- `face_found: false` or low `face_visible_pct` → the shot is B-roll/screen or
  the face is turned away; check a contact sheet before trusting it.
- For text *behind* the head (subject matting), use HyperFrames
  `embedded-captions` — this map only tells you where the face is.

The detector is OpenCV YuNet (`tools/models/`), runs locally, no API key.
