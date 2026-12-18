#!/usr/bin/env python3
"""Find B-roll clips that are not in the index yet and make a contact sheet for each.

Claude then looks at each sheet and fills in the description/tags in INDEX.md.

Usage:
  broll_scan.py [BROLL_DIR] [--index BROLL_DIR/INDEX.md] [--frames 6]
"""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

VIDEO_EXT = {".mp4", ".mov", ".m4v", ".mkv", ".webm", ".avi", ".mts"}
HERE = Path(__file__).resolve().parent


def probe(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=width,height:format=duration", "-of", "json", str(path)],
        capture_output=True, text=True)
    if out.returncode:
        return None
    info = json.loads(out.stdout)
    if not info.get("streams"):
        return None
    s = info["streams"][0]
    return float(info["format"].get("duration", 0)), int(s["width"]), int(s["height"])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("broll_dir", nargs="?", default=str(HERE.parent / "broll"))
    ap.add_argument("--index")
    ap.add_argument("--frames", type=int, default=6)
    args = ap.parse_args()

    root = Path(args.broll_dir).expanduser().resolve()
    index = Path(args.index) if args.index else root / "INDEX.md"
    sheets_dir = root / ".sheets"
    if not index.exists():
        index.write_text("# B-roll index\n\nOne entry per clip. Claude fills in description, tags and "
                         "\"good for\" after viewing each contact sheet.\n")
    known = index.read_text()

    # os.walk with followlinks so a symlinked external drive (broll/ssd -> /Volumes/...) is scanned too
    found = []
    for dirpath, dirnames, filenames in os.walk(root, followlinks=True):
        dirnames[:] = [d for d in dirnames if not d.startswith(".")]
        found += [Path(dirpath) / f for f in filenames if Path(f).suffix.lower() in VIDEO_EXT and not f.startswith("._")]

    new = []
    for path in sorted(found):
        rel = path.relative_to(root).as_posix()
        if f"`{rel}`" in known:
            continue
        meta = probe(path)
        if not meta:
            print(f"skip (unreadable): {rel}", file=sys.stderr)
            continue
        dur, w, h = meta
        sheet = sheets_dir / (rel.replace("/", "__") + ".png")
        subprocess.run([sys.executable, str(HERE / "contact_sheet.py"), str(path), "-o", str(sheet),
                        "--count", str(args.frames), "--cols", "3", "--width", "320"],
                       check=True, capture_output=True)
        orient = "vertical" if h > w else "horizontal" if w > h else "square"
        new.append(f"\n## `{rel}`\n- {dur:.1f}s · {w}x{h} · {orient}\n- sheet: `{sheet.relative_to(root).as_posix()}`\n"
                   f"- description: TODO\n- tags: TODO\n- good for: TODO\n")

    if new:
        with index.open("a") as f:
            f.writelines(new)
    todo = known.count("description: TODO") + len(new)
    print(json.dumps({"index": str(index), "new_clips": len(new), "entries_needing_description": todo}))


if __name__ == "__main__":
    main()
