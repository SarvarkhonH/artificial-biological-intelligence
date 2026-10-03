"""Benchmark seeds (D07).

DEV seeds are public: builders may look at them, debug on them, and every RESEARCH_LOG number from the
benchmarks quotes them. HIDDEN seeds are drawn from os.urandom by the Evaluator into
benchmarks/.hidden_seeds.json (gitignored). Builders may not read that file (honour system, D07);
Phase 7 regenerates it in case it leaked.

    python -m benchmarks.seeds --make-hidden 20      # once, by the Evaluator; prints only the count
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

DEV_SEEDS = (0, 1, 2, 3, 4, 5, 6, 7, 8, 9)
HIDDEN_PATH = Path(__file__).resolve().parent / ".hidden_seeds.json"


def dev_seeds(n: int = 5) -> list[int]:
    if n > len(DEV_SEEDS):
        raise ValueError(f"only {len(DEV_SEEDS)} dev seeds")
    return list(DEV_SEEDS[:n])


def make_hidden(n: int = 20, path: Path = HIDDEN_PATH, overwrite: bool = False) -> int:
    if path.exists() and not overwrite:
        raise FileExistsError(f"{path} exists; pass overwrite=True only when rotating hidden seeds (Phase 7)")
    seeds = sorted({int.from_bytes(os.urandom(4), "little") % 2_000_000_000 + 1_000_000 for _ in range(n * 2)})[:n]
    path.write_text(json.dumps({"n": len(seeds), "seeds": seeds}), encoding="utf-8")
    return len(seeds)


def hidden_seeds(path: Path = HIDDEN_PATH) -> list[int]:
    """For the Evaluator's final runs only."""
    return list(json.loads(path.read_text(encoding="utf-8"))["seeds"])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--make-hidden", type=int, default=0)
    ap.add_argument("--overwrite", action="store_true")
    a = ap.parse_args()
    if a.make_hidden:
        print(f"wrote {make_hidden(a.make_hidden, overwrite=a.overwrite)} hidden seeds to {HIDDEN_PATH.name}")
