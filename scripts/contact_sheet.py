#!/usr/bin/env python3
"""Tile frames from a video into one labeled PNG so Claude can "see" it cheaply.

Usage:
  contact_sheet.py VIDEO -o sheet.png --count 12          # evenly spaced
  contact_sheet.py VIDEO -o sheet.png --every 2           # one frame every 2s
  contact_sheet.py VIDEO -o sheet.png --times 3.2,10,14.5 # exact timestamps
  contact_sheet.py VIDEO -o sheet.png --fps 2 --start 0 --end 30  # dense sampling
"""
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


def probe(video):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=width,height:format=duration", "-of", "json", video],
        capture_output=True, text=True, check=True)
    info = json.loads(out.stdout)
    s = info["streams"][0]
    return float(info["format"]["duration"]), int(s["width"]), int(s["height"])


def fmt(t):
    return f"{int(t // 60)}:{t % 60:05.2f}"


def grab(video, t, path, width):
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", video,
         "-frames:v", "1", "-vf", f"scale={width}:-2", str(path)],
        check=True)
    return path.exists()


def pick_times(args, duration):
    start = max(0.0, args.start or 0.0)
    end = min(duration, args.end or duration)
    end = max(start, end - 0.05)  # last decodable frame sits just before the end
    if args.times:
        return [min(max(0.0, float(x)), end) for x in args.times.split(",") if x.strip()]
    if args.fps:
        step = 1.0 / args.fps
    elif args.every:
        step = args.every
    else:
        n = max(1, args.count)
        return [start + (end - start) * (i + 0.5) / n for i in range(n)]
    times, t = [], start
    while t <= end:
        times.append(t)
        t += step
    return times


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("-o", "--out", required=True)
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--count", type=int, default=12)
    g.add_argument("--every", type=float)
    g.add_argument("--fps", type=float)
    g.add_argument("--times")
    ap.add_argument("--start", type=float)
    ap.add_argument("--end", type=float)
    ap.add_argument("--cols", type=int, default=4)
    ap.add_argument("--width", type=int, default=480, help="width of each tile in px")
    ap.add_argument("--max-tiles", type=int, default=48,
                    help="split into numbered sheets past this many tiles")
    args = ap.parse_args()

    duration, _, _ = probe(args.video)
    times = pick_times(args, duration)
    if not times:
        sys.exit("no timestamps selected")

    font = ImageFont.load_default(size=max(14, args.width // 24))
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    written = []
    with tempfile.TemporaryDirectory() as tmp:
        tiles = []
        for i, t in enumerate(times):
            p = Path(tmp) / f"{i:05d}.png"
            if grab(args.video, t, p, args.width):
                tiles.append((t, Image.open(p).convert("RGB")))
        if not tiles:
            sys.exit("ffmpeg returned no frames")
        chunks = [tiles[i:i + args.max_tiles] for i in range(0, len(tiles), args.max_tiles)]
        for ci, chunk in enumerate(chunks):
            tw, th = chunk[0][1].size
            cols = min(args.cols, len(chunk))
            rows = (len(chunk) + cols - 1) // cols
            sheet = Image.new("RGB", (cols * tw, rows * th), (0, 0, 0))
            draw = ImageDraw.Draw(sheet)
            for i, (t, im) in enumerate(chunk):
                x, y = (i % cols) * tw, (i // cols) * th
                sheet.paste(im.resize((tw, th)), (x, y))
                label = fmt(t)
                box = draw.textbbox((x + 6, y + 6), label, font=font)
                draw.rectangle((box[0] - 4, box[1] - 3, box[2] + 4, box[3] + 3), fill=(0, 0, 0))
                draw.text((x + 6, y + 6), label, fill=(255, 220, 0), font=font)
            path = out if len(chunks) == 1 else out.with_name(f"{out.stem}_{ci + 1:02d}{out.suffix}")
            sheet.save(path)
            written.append(str(path))
    print(json.dumps({"sheets": written, "frames": len(times), "duration": round(duration, 2)}))


if __name__ == "__main__":
    main()
