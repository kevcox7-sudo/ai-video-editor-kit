#!/usr/bin/env python3
"""Map where the speaker's face is over time, and which screen zones are safe for text.

Samples the video every N seconds, runs OpenCV's YuNet face detector, and writes
JSON with a per-sample face box (normalized 0-1), a per-segment summary, and a
3x3 grid of "safe" cells that the face never touches (with a margin).

With --all-faces (podcasts, interviews) every face is mapped, not just the
largest: unsafe cells cover all of them, and `face_slots` gives the median box
of each person by screen position (left / center / right) for reframing.

Usage:
  face_map.py VIDEO -o face_map.json [--every 0.5] [--margin 0.06] [--all-faces]
"""
import argparse
import json
from pathlib import Path

import cv2
import numpy as np

MODEL = Path(__file__).resolve().parent.parent / "tools/models/face_detection_yunet_2023mar.onnx"
CELLS = [["top-left", "top-center", "top-right"],
         ["middle-left", "center", "middle-right"],
         ["bottom-left", "bottom-center", "bottom-right"]]


def norm_box(f, w, h):
    x, y, fw, fh = f[:4]
    x0, y0 = max(0.0, x / w), max(0.0, y / h)
    x1, y1 = min(1.0, (x + fw) / w), min(1.0, (y + fh) / h)
    return [round(float(v), 4) for v in (x0, y0, x1, y1)]


def detect_all(det, frame):
    h, w = frame.shape[:2]
    det.setInputSize((w, h))
    _, faces = det.detect(frame)
    if faces is None or len(faces) == 0:
        return []
    faces = sorted(faces, key=lambda f: f[2] * f[3], reverse=True)
    return [norm_box(f, w, h) for f in faces]


def detect(det, frame):
    boxes = detect_all(det, frame)
    return boxes[0] if boxes else None


def cells_hit(box, margin):
    x0, y0, x1, y1 = box[0] - margin, box[1] - margin, box[2] + margin, box[3] + margin
    hit = set()
    for r in range(3):
        for c in range(3):
            cx0, cy0, cx1, cy1 = c / 3, r / 3, (c + 1) / 3, (r + 1) / 3
            if x0 < cx1 and x1 > cx0 and y0 < cy1 and y1 > cy0:
                hit.add(CELLS[r][c])
    return hit


def side(box):
    cx = (box[0] + box[2]) / 2
    return "left" if cx < 0.4 else "right" if cx > 0.6 else "center"


def face_slots(samples):
    """Median face box per screen third (left/center/right), for multi-person shots."""
    slots = {}
    for s in samples:
        for b in s.get("faces", []):
            slots.setdefault(side(b), []).append(b)
    return {k: {"median_face": [round(float(v), 4) for v in np.median(np.array(v), axis=0)],
                "visible_pct": round(100 * len(v) / max(1, len(samples)), 1)}
            for k, v in sorted(slots.items())}


def summarize(samples, margin):
    if any("faces" in s for s in samples):
        boxes = [b for s in samples for b in s.get("faces", [])]
    else:
        boxes = [s["face"] for s in samples if s["face"]]
    if not boxes:
        return {"face_found": False}
    arr = np.array(boxes)
    union = [float(arr[:, 0].min()), float(arr[:, 1].min()), float(arr[:, 2].max()), float(arr[:, 3].max())]
    hit = set()
    for b in boxes:
        hit |= cells_hit(b, margin)
    # The body sits under the face, so the cells below any face cell are unsafe too.
    for r in range(3):
        for c in range(3):
            if CELLS[r][c] in hit:
                for rr in range(r + 1, 3):
                    hit.add(CELLS[rr][c])
    median = [round(float(v), 4) for v in np.median(arr, axis=0)]
    return {
        "face_found": True,
        "face_visible_pct": round(100 * sum(1 for s in samples if s["face"]) / len(samples), 1),
        "median_face": median,
        "face_union": [round(v, 4) for v in union],
        "face_side": side(median),
        "unsafe_cells": sorted(hit),
        "safe_cells": [c for row in CELLS for c in row if c not in hit],
        **({"face_slots": face_slots(samples)} if any("faces" in s for s in samples) else {}),
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("-o", "--out", required=True)
    ap.add_argument("--every", type=float, default=0.5, help="seconds between samples")
    ap.add_argument("--margin", type=float, default=0.06, help="padding around the face, as a fraction of frame")
    ap.add_argument("--segment", type=float, default=5.0, help="summary window length in seconds")
    ap.add_argument("--score", type=float, default=0.7, help="detector confidence threshold")
    ap.add_argument("--start", type=float, default=0.0, help="only map from this source time (s)")
    ap.add_argument("--end", type=float, help="only map up to this source time (s)")
    ap.add_argument("--all-faces", action="store_true", help="map every face (podcasts, interviews), not just the largest")
    args = ap.parse_args()

    cap = cv2.VideoCapture(args.video)
    if not cap.isOpened():
        raise SystemExit(f"cannot open {args.video}")
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    w, h = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    duration = n / fps if n else 0.0
    det = cv2.FaceDetectorYN.create(str(MODEL), "", (w, h), args.score, 0.3, 5)

    if args.end:
        duration = min(duration, args.end)
    samples, t = [], max(0.0, args.start)
    while t < duration:
        cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
        ok, frame = cap.read()
        if not ok:
            break
        if args.all_faces:
            boxes = detect_all(det, frame)
            samples.append({"t": round(t, 3), "face": boxes[0] if boxes else None, "faces": boxes})
        else:
            samples.append({"t": round(t, 3), "face": detect(det, frame)})
        t += args.every
    cap.release()

    segments = []
    seg_start = max(0.0, args.start)
    while seg_start < duration:
        seg = [s for s in samples if seg_start <= s["t"] < seg_start + args.segment]
        if seg:
            segments.append({"start": round(seg_start, 2), "end": round(min(duration, seg_start + args.segment), 2),
                             **summarize(seg, args.margin)})
        seg_start += args.segment

    result = {
        "video": str(Path(args.video).resolve()),
        "width": w, "height": h, "duration": round(duration, 2),
        "orientation": "vertical" if h > w else "horizontal" if w > h else "square",
        "overall": summarize(samples, args.margin),
        "segments": segments,
        "samples": samples,
    }
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(result, indent=1))
    o = result["overall"]
    print(json.dumps({"out": args.out, "orientation": result["orientation"], **{k: o.get(k) for k in
                      ("face_found", "face_visible_pct", "face_side", "safe_cells", "face_slots")}}))


if __name__ == "__main__":
    main()
