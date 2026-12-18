#!/usr/bin/env python3
"""Build the evidence pack the review-gate model looks at.

Writes into OUT_DIR:
  overview*.png  - frames across the whole render
  cuts*.png      - one row per cut: just before / at / just after
  report.json    - duration check, loudness (integrated LUFS, true peak), cut times

Cut times come from the EDL (video-use edl.json) when given, otherwise from
ffmpeg scene-change detection.

Usage:
  review_prep.py RENDER.mp4 -o OUT_DIR [--edl edit/edl.json]
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def duration(video):
    out = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video])
    return float(out.stdout.strip())


def cuts_from_edl(edl_path):
    edl = json.loads(Path(edl_path).read_text())
    t, cuts = 0.0, []
    for r in edl.get("ranges", [])[:-1]:
        t += float(r["end"]) - float(r["start"])
        cuts.append(round(t, 3))
    return cuts, edl.get("total_duration_s")


def cuts_from_scenes(video, threshold):
    out = run(["ffmpeg", "-hide_banner", "-i", video, "-vf",
               f"select='gt(scene,{threshold})',showinfo", "-an", "-f", "null", "-"])
    return [round(float(m), 3) for m in re.findall(r"pts_time:([\d.]+)", out.stderr)]


def loudness(video):
    out = run(["ffmpeg", "-hide_banner", "-nostats", "-i", video, "-af", "ebur128=peak=true", "-f", "null", "-"])
    tail = out.stderr[out.stderr.rfind("Summary:"):]
    i = re.search(r"I:\s+(-?[\d.]+) LUFS", tail)
    p = re.search(r"Peak:\s+(-?[\d.]+) dBFS", tail)
    lra = re.search(r"LRA:\s+(-?[\d.]+) LU", tail)
    return {"integrated_lufs": float(i.group(1)) if i else None,
            "true_peak_dbtp": float(p.group(1)) if p else None,
            "loudness_range_lu": float(lra.group(1)) if lra else None}


def sheet(video, out, **kw):
    cmd = [sys.executable, str(HERE / "contact_sheet.py"), video, "-o", str(out)]
    for k, v in kw.items():
        cmd += [f"--{k.replace('_', '-')}", str(v)]
    res = run(cmd)
    if res.returncode:
        raise SystemExit(res.stderr)
    return json.loads(res.stdout)["sheets"]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("-o", "--out", required=True)
    ap.add_argument("--edl")
    ap.add_argument("--scene-threshold", type=float, default=0.3)
    ap.add_argument("--overview-frames", type=int, default=24)
    args = ap.parse_args()

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    dur = duration(args.video)

    expected = None
    if args.edl:
        cuts, expected = cuts_from_edl(args.edl)
        source = "edl"
    else:
        cuts = cuts_from_scenes(args.video, args.scene_threshold)
        source = "scene-detect"

    overview = sheet(args.video, out / "overview.png", count=args.overview_frames, cols=6, width=360)
    cut_sheets = []
    if cuts:
        times = []
        for c in cuts:
            times += [max(0.0, c - 0.4), c + 0.04, min(dur - 0.05, c + 0.4)]
        cut_sheets = sheet(args.video, out / "cuts.png", times=",".join(f"{t:.3f}" for t in times),
                           cols=3, width=360, max_tiles=36)

    report = {
        "video": str(Path(args.video).resolve()),
        "duration_s": round(dur, 2),
        "expected_duration_s": expected,
        "duration_ok": None if expected is None else abs(dur - float(expected)) < 0.5,
        "cut_source": source,
        "cuts_s": cuts,
        "loudness": loudness(args.video),
        "targets": {"integrated_lufs": -14, "true_peak_max_dbtp": -1},
        "overview_sheets": overview,
        "cut_sheets": cut_sheets,
        "cut_sheet_layout": "each row = one cut: [0.4s before | just after | 0.4s after]",
    }
    (out / "report.json").write_text(json.dumps(report, indent=1))
    print(json.dumps({k: report[k] for k in ("duration_s", "duration_ok", "loudness", "overview_sheets", "cut_sheets")}))


if __name__ == "__main__":
    main()
