#!/usr/bin/env python3
"""Numbered versions of a video's edit choices, so any small change can be undone or changed again.

A video's folder lists the files that hold its edit choices in history/FILES (one path per line, relative to the
folder; an optional line "build: <command>" says how to rebuild). Each save copies those files to history/vNNN/ and
adds one line to history/CHANGELOG.md. Nothing is ever deleted: a restore first saves the current state (if it was
not saved), then saves the restored state as a new version, so you can always step forward again.

  $PY scripts/edit_versions.py init    <folder> --files edits.toml make_x.py --build "<command>"
  $PY scripts/edit_versions.py save    <folder> -m "what changed and why (the user's words if theirs)"
  $PY scripts/edit_versions.py log     <folder>
  $PY scripts/edit_versions.py diff    <folder> [vA] [vB]   (default: last saved version -> files now)
  $PY scripts/edit_versions.py restore <folder> vNNN          (then run the build line it prints)

Small, text-only snapshots: renders are never copied here (the build caches its own pieces).
"""
import argparse
import difflib
import json
import shutil
import sys
import time
from pathlib import Path


def hist(d):
    return d / "history"


def files(d):
    f = hist(d) / "FILES"
    if not f.exists():
        sys.exit(f"{d}: no history/FILES yet (run init first)")
    lines = [x.strip() for x in f.read_text().splitlines() if x.strip() and not x.strip().startswith("#")]
    build = next((x[6:].strip() for x in lines if x.startswith("build:")), None)
    return [x for x in lines if not x.startswith("build:")], build


def versions(d):
    return sorted(p.name for p in hist(d).glob("v[0-9][0-9][0-9]") if p.is_dir())


def same_as(d, v):
    fs, _ = files(d)
    return all((d / f).exists() and (hist(d) / v / f).exists()
               and (d / f).read_bytes() == (hist(d) / v / f).read_bytes() for f in fs)


def init(d, fl, build):
    h = hist(d)
    h.mkdir(parents=True, exist_ok=True)
    (h / "FILES").write_text("# Files that hold this video's edit choices (relative to its folder)\n"
                             + "".join(f"{f}\n" for f in fl) + (f"build: {build}\n" if build else ""))
    if not (h / "CHANGELOG.md").exists():
        (h / "CHANGELOG.md").write_text(
            "# Versions of this video's edit choices\n\nNewest last. Undo or go back with\n"
            f"`$PY scripts/edit_versions.py restore {d} vNNN`, then rebuild.\n\n")
    print(f"versioning {', '.join(fl)} in {h}")


def save(d, msg):
    fs, _ = files(d)
    vs = versions(d)
    if vs and same_as(d, vs[-1]):
        print(f"nothing changed since {vs[-1]}")
        return vs[-1]
    v = f"v{(int(vs[-1][1:]) + 1) if vs else 1:03d}"
    for f in fs:
        dst = hist(d) / v / f
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(d / f, dst)
    stamp = time.strftime("%Y-%m-%d %H:%M")
    (hist(d) / v / "info.json").write_text(json.dumps({"version": v, "saved": stamp, "message": msg}, indent=1))
    with open(hist(d) / "CHANGELOG.md", "a") as fh:
        fh.write(f"- {v} ({stamp}): {msg}\n")
    print(f"saved {v}: {msg}")
    return v


def text_of(d, v, f):
    p = (d / f) if v == "now" else (hist(d) / v / f)
    return p.read_text().splitlines(keepends=True) if p.exists() else []


def diff(d, a=None, b=None):
    vs = versions(d)
    if not vs:
        sys.exit("no versions saved yet")
    a, b = a or vs[-1], b or "now"
    fs, _ = files(d)
    out = []
    for f in fs:
        out += difflib.unified_diff(text_of(d, a, f), text_of(d, b, f), f"{a}/{f}", f"{b}/{f}")
    print("".join(out) or f"no differences between {a} and {b}")


def restore(d, v):
    vs = versions(d)
    if v not in vs:
        sys.exit(f"no {v}; versions: {', '.join(vs)}")
    if not same_as(d, vs[-1]):
        save(d, f"unsaved changes, kept before restoring {v}")
    fs, build = files(d)
    for f in fs:
        src = hist(d) / v / f
        if src.exists():
            shutil.copy2(src, d / f)
    save(d, f"restored {v}")
    if build:
        print(f"now rebuild: {build}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["init", "save", "log", "diff", "restore"])
    ap.add_argument("folder", type=Path)
    ap.add_argument("versions", nargs="*")
    ap.add_argument("-m", "--message")
    ap.add_argument("--files", nargs="+")
    ap.add_argument("--build")
    x = ap.parse_args()
    d = x.folder.resolve()
    if x.cmd == "init":
        init(d, x.files or ["edits.toml"], x.build)
    elif x.cmd == "save":
        if not x.message:
            sys.exit("say what changed and why: -m \"...\"")
        save(d, x.message)
    elif x.cmd == "log":
        print((hist(d) / "CHANGELOG.md").read_text())
    elif x.cmd == "diff":
        diff(d, *(x.versions[:2]))
    else:
        if not x.versions:
            sys.exit("which version? e.g. restore <folder> v001")
        restore(d, x.versions[0])
