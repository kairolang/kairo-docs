#!/usr/bin/env python3
"""Freeze the docs of a shipped release and start the next one.

    python3 scripts/cut_release.py RELEASE NEXT --seed SEED [--dry-run]

The root of this repository documents the release in progress, named by the
one line of VERSION. When that release ships, this script:

  1. checks that VERSION is RELEASE and that versions/RELEASE does not exist;
  2. copies every page and asset of the root (not .git, .github, versions/,
     scripts/, VERSION, README/CONTRIBUTING/LICENSE files) to versions/RELEASE/;
  3. replaces the release tokens in the copied pages with that release's
     values: %RELEASE% -> RELEASE, %SEED% -> SEED. The website fills a token
     with its newest release, so a token left in the copy would make the
     frozen docs name (and install) a later release;
  4. writes versions/RELEASE/VERSION (RELEASE) and versions/RELEASE/dates.json:
     each page's last-change date at the cut (its last commit, or its file
     time when it has uncommitted edits) with the hash of the copied text, so
     the website keeps dating an unchanged page by the original edit rather
     than by the commit that adds the copy;
  5. writes NEXT to VERSION.

It commits nothing. The website serves the copy at /docs/RELEASE/... once it
builds against this commit; the root keeps the /docs/... URLs.

SEED is the oldest release that can build that release's compiler from
source: the value the website fills %SEED% with at the time of the cut.
Standard library only, so it runs wherever Python 3.8+ does.
"""
import argparse
import datetime
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARCHIVE = "versions"
SEMVER = re.compile(r"^\d+\.\d+\.\d+$")
# Repository files that are not part of the docs.
SKIP_NAMES = {".git", ".github", ARCHIVE, "scripts", "VERSION", "node_modules"}
SKIP_PREFIXES = ("README", "CONTRIBUTING", "LICENSE")
PAGE_EXT = (".md", ".mdx")
TOKENS = ("%RELEASE%", "%SEED%")


def version_key(v):
    return tuple(int(p) for p in v.split("."))


def fail(msg):
    sys.stderr.write(f"cut_release: {msg}\n")
    sys.exit(1)


def git(*args):
    try:
        return subprocess.run(
            ["git", "-c", "core.quotepath=off", *args],
            cwd=ROOT, capture_output=True, text=True, check=True,
        ).stdout
    except (OSError, subprocess.CalledProcessError):
        return ""


def page_files(root):
    """Relative paths (forward slashes) of the files of the docs, sorted."""
    out = []
    for name in sorted(os.listdir(root)):
        if name in SKIP_NAMES or name.startswith(".") or name.startswith(SKIP_PREFIXES):
            continue
        path = os.path.join(root, name)
        if os.path.isdir(path):
            for dirpath, dirnames, filenames in os.walk(path):
                dirnames[:] = sorted(d for d in dirnames if not d.startswith("."))
                for f in sorted(filenames):
                    if f.startswith("."):
                        continue
                    rel = os.path.relpath(os.path.join(dirpath, f), root)
                    out.append(rel.replace(os.sep, "/"))
        else:
            out.append(name)
    return out


def last_changed(rel, dirty):
    """ISO date of a file's last change: its mtime when it has uncommitted
    edits (or is untracked), else its last commit."""
    path = os.path.join(ROOT, rel)
    if rel not in dirty:
        out = git("log", "-1", "--format=%cI", "--", rel).strip()
        if out:
            return out
    ts = os.stat(path).st_mtime
    return datetime.datetime.fromtimestamp(ts, datetime.timezone.utc).isoformat()


def dirty_files():
    """Paths with uncommitted changes or untracked, relative to ROOT."""
    out = set()
    for line in git("status", "--porcelain", "--untracked-files=all", "--", ".").splitlines():
        if len(line) > 3:
            path = line[3:].split(" -> ")[-1].strip('"')
            out.add(path)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("release", help="the release that shipped (X.Y.Z): VERSION must name it")
    ap.add_argument("next", help="the release the root documents from now on (X.Y.Z)")
    ap.add_argument("--seed", required=True, help="value of %%SEED%% for the frozen copy (X.Y.Z)")
    ap.add_argument("--dry-run", action="store_true", help="list what would be copied; write nothing")
    a = ap.parse_args()

    for name, v in (("RELEASE", a.release), ("NEXT", a.next), ("--seed", a.seed)):
        if not SEMVER.match(v):
            fail(f"{name} must be X.Y.Z, got {v!r}")
    if version_key(a.next) <= version_key(a.release):
        fail(f"NEXT ({a.next}) must be newer than RELEASE ({a.release})")

    version_file = os.path.join(ROOT, "VERSION")
    try:
        with open(version_file, encoding="utf-8") as f:
            current = f.read().strip()
    except FileNotFoundError:
        fail("no VERSION file at the root of the docs")
    if current != a.release:
        fail(f"VERSION says {current}, not {a.release}: the root documents {current}")

    dest = os.path.join(ROOT, ARCHIVE, a.release)
    if os.path.exists(dest):
        fail(f"{os.path.relpath(dest, ROOT)} exists: {a.release} was cut already")

    files = page_files(ROOT)
    pages = [f for f in files if f.endswith(PAGE_EXT)]
    if not pages:
        fail("no pages found at the root of the docs")
    if a.dry_run:
        for f in files:
            print(f)
        print(f"{len(files)} files ({len(pages)} pages) would go to {ARCHIVE}/{a.release}/; VERSION -> {a.next}")
        return

    dirty = dirty_files()
    values = {"%RELEASE%": a.release, "%SEED%": a.seed}
    tmp = os.path.join(ROOT, ARCHIVE, f".{a.release}.partial")
    if os.path.exists(tmp):
        shutil.rmtree(tmp)
    dates = {}
    try:
        for rel in files:
            src = os.path.join(ROOT, rel)
            out = os.path.join(tmp, rel)
            os.makedirs(os.path.dirname(out), exist_ok=True)
            if rel.endswith(PAGE_EXT):
                with open(src, encoding="utf-8", newline="") as f:
                    text = f.read()
                for token, value in values.items():
                    text = text.replace(token, value)
                data = text.encode("utf-8")
                with open(out, "wb") as f:
                    f.write(data)
                dates[rel] = {"date": last_changed(rel, dirty), "sha256": hashlib.sha256(data).hexdigest()}
            else:
                shutil.copy2(src, out)
                with open(src, "rb") as f:
                    if any(t.encode() in f.read() for t in TOKENS):
                        print(f"cut_release: warning: {rel} holds a release token and is copied unchanged")
        with open(os.path.join(tmp, "VERSION"), "w", encoding="utf-8") as f:
            f.write(a.release + "\n")
        with open(os.path.join(tmp, "dates.json"), "w", encoding="utf-8") as f:
            json.dump({
                "release": a.release,
                "seed": a.seed,
                "cut": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
                "pages": dates,
            }, f, indent=1, sort_keys=True)
            f.write("\n")
        os.rename(tmp, dest)
    except BaseException:
        shutil.rmtree(tmp, ignore_errors=True)
        raise

    with open(version_file, "w", encoding="utf-8") as f:
        f.write(a.next + "\n")
    print(f"froze {len(pages)} pages ({len(files)} files) in {ARCHIVE}/{a.release}/; VERSION is now {a.next}")
    print(f"next: review, then commit {ARCHIVE}/{a.release}/ and VERSION together")


if __name__ == "__main__":
    main()
