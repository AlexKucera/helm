#!/usr/bin/env python3
"""Detect local-optimum collapse and recommend a cold restart (Option D).

Compares the structural fingerprint of each of the last N commits against the
window before it. If too many recent commits look the same, the agent has
fallen into a local novelty optimum — print a restart recommendation.

ponytail: no AST parser, no language model. A normalized line-hash of the diff
is a coarse fingerprint, intentionally cheap. It catches "same shape of change
repeated" (the autoregressive-collapse signature) without false-precision. If
this gives false positives, raise --window or --threshold.

Usage:
  python3 converge.py                 # check last 5 commits, threshold 0.6
  python3 converge.py --window 8 --threshold 0.7
"""
from __future__ import annotations
import argparse
import hashlib
import subprocess
import sys
from collections import Counter
from pathlib import Path

# Scripts live in harness/ but the git repo (and the commits we fingerprint) is
# one level up at the project root.
ROOT = Path(__file__).resolve().parent.parent


def git(*args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(ROOT), *args],
        check=True, capture_output=True, text=True,
    ).stdout


def fingerprint(commit: str) -> str:
    """Normalized structural hash of a commit's diff.

    Lowercased, whitespace-collapsed added/removed lines, ignoring file paths
    and commit metadata. Two commits that 'add a validation layer' in different
    files land on the same fingerprint — that's the point.
    """
    diff = git("show", "--no-color", "--no-prefix", "--unified=0", commit)
    lines = []
    for line in diff.splitlines():
        if line.startswith("+++") or line.startswith("---"):
            continue
        if line.startswith("+") or line.startswith("-"):
            norm = " ".join(line[1:].lower().split())
            if norm:
                lines.append(norm)
    return hashlib.sha1("\n".join(lines).encode()).hexdigest()[:12]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--window", type=int, default=5, help="recent commits to inspect")
    ap.add_argument("--threshold", type=float, default=0.6,
                    help="fraction of the window on one fingerprint => collapse")
    ap.add_argument("--base", default="main", help="branch/commit to count from")
    args = ap.parse_args()

    try:
        revs = git("rev-list", f"-{args.window}", args.base).split()
    except subprocess.CalledProcessError:
        print(f"no commits on {args.base} yet; nothing to compare")
        return 0
    if len(revs) < args.window:
        print(f"only {len(revs)} commits on {args.base}; nothing to compare yet")
        return 0

    fps = [fingerprint(r) for r in revs]
    most_common, count = Counter(fps).most_common(1)[0]
    ratio = count / len(fps)

    print(f"window={len(fps)} most_common_fingerprint={most_common} ratio={ratio:.2f}")
    if ratio >= args.threshold:
        print(f"COLLAPSE DETECTED: {count}/{len(fps)} commits share a fingerprint.")
        print("Recommend: cold restart — fresh context + `python3 harness/draw.py` for new constraints.")
        return 1
    print("healthy divergence.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
