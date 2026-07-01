#!/usr/bin/env python3
"""External randomizer. The HUMAN runs this before each run — never the agent.

ponytail: the whole point of the deck is that the agent does NOT choose its
own constraints. Putting the draw inside the agent would re-Goodhart it.
This script is non-agent noise (random.sample), which is what breaks the
autoregressive drift to a local novelty optimum.
"""
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DECK = ROOT / "deck.md"
ACTIVE = ROOT / ".constraints.active"


def draw(n: int = 3) -> list[str]:
    constraints = [
        line.strip()
        for line in DECK.read_text().splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    ]
    if not constraints:
        sys.exit(f"{DECK} has no constraints (only comments/blank lines)")
    return random.sample(constraints, min(n, len(constraints)))


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    picked = draw(n)
    ACTIVE.write_text("\n".join(picked) + "\n")
    print(f"Drew {len(picked)} constraint(s) into {ACTIVE}:")
    for c in picked:
        print(f"  - {c}")
