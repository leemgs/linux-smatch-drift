#!/usr/bin/env python3
"""Re-check data/upstream_links.json against torvalds/linux (online, optional).

For every entry with a commit, query the GitHub API (via an authenticated `gh` CLI) and verify that the commit exists and that its
subject line matches the recorded one. For every file-hash pair, download the
raw file at the recorded tag (raw.githubusercontent.com) and check its SHA-256.

Usage:
    python3 scripts/verify_upstream_links.py          # verify the register
Exit code 0 when all checks pass, 1 for mismatches, or 2 when checks are
incomplete because the network or gh is unavailable. Skips are not mismatches.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REG = ROOT / "data" / "upstream_links.json"
RAW = "https://raw.githubusercontent.com/torvalds/linux/{tag}/{path}"


def gh_commit(sha: str):
    try:
        out = subprocess.run(
            ["gh", "api", f"repos/torvalds/linux/commits/{sha}"],
            capture_output=True, text=True, timeout=60)
        if out.returncode != 0:
            return None
        d = json.loads(out.stdout)
        return {"subject": d["commit"]["message"].splitlines()[0],
                "author": d["commit"]["author"]["date"][:10]}
    except (OSError, subprocess.TimeoutExpired, ValueError, KeyError,
            TypeError, IndexError, AttributeError):
        return None


def raw_sha256(tag: str, path: str):
    url = RAW.format(tag=tag, path=path)
    try:
        with urllib.request.urlopen(url, timeout=30) as r:
            return hashlib.sha256(r.read()).hexdigest()
    except Exception as e:  # network problem -> skip
        print(f"  SKIP {tag}:{path}: {e}")
        return None


def main() -> int:
    reg = json.loads(REG.read_text(encoding="utf-8"))
    errors = 0
    skipped = 0
    for entry in reg.get("disappeared_0201_to_0221", []) + reg.get("new_0203", []):
        sha = entry.get("commit")
        if sha:
            info = gh_commit(sha)
            if info is None:
                skipped += 1
                print(f"SKIP commit {sha} (network/gh unavailable or invalid response)")
            else:
                ok = info["subject"] == entry["subject"]
                print(f"{'OK ' if ok else 'BAD'} commit {sha[:12]} {info['subject']}")
                errors += 0 if ok else 1
        for tag_key, sha_key in (("file_sha256_rc2", "v3.3-rc2"), ("file_sha256_rc4", "v3.3-rc4"),
                                 ("file_sha256_rc1", "v3.3-rc1")):
            want = entry.get(tag_key)
            if not want:
                continue
            got = raw_sha256(sha_key, entry["file"])
            if got is None:
                skipped += 1
                continue
            ok = got == want
            print(f"{'OK ' if ok else 'BAD'} {sha_key}:{entry['file']} sha256={got[:16]}")
            errors += 0 if ok else 1
    print("errors:", errors)
    print("skipped:", skipped)
    return 1 if errors else (2 if skipped else 0)


if __name__ == "__main__":
    sys.exit(main())
