"""Run directories and plain CSV/JSON logging.

Every experiment writes to results/<experiment>/<run-id>/ with:
  config.json  — everything needed to reproduce the run (incl. git commit if any)
  *.csv        — metrics, one row per logging tick
  summary.json — final numbers quoted in RESEARCH_LOG.md
"""
from __future__ import annotations

import csv
import dataclasses
import datetime as _dt
import json
import subprocess
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"


def git_commit() -> str | None:
    try:
        out = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, timeout=5)
        return out.stdout.strip() or None
    except Exception:
        return None


def _jsonable(x: Any) -> Any:
    if dataclasses.is_dataclass(x):
        return {k: _jsonable(v) for k, v in dataclasses.asdict(x).items()}
    if isinstance(x, dict):
        return {k: _jsonable(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_jsonable(v) for v in x]
    if hasattr(x, "item"):
        return x.item()
    return x


def new_run(experiment: str, config: Any, tag: str = "") -> Path:
    stamp = _dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    run = RESULTS / experiment / (stamp + (f"-{tag}" if tag else ""))
    run.mkdir(parents=True, exist_ok=True)
    meta = {"experiment": experiment, "created": stamp, "git_commit": git_commit(), "config": _jsonable(config)}
    (run / "config.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    return run


def write_json(path: Path, data: Any) -> None:
    path.write_text(json.dumps(_jsonable(data), indent=2), encoding="utf-8")


class CsvLog:
    """Append-only CSV. Columns fixed by the first row."""

    def __init__(self, path: Path, mode: str = "w"):
        self.path = path
        fields = None
        if mode == "a" and path.exists() and path.stat().st_size > 0:
            with open(path, newline="", encoding="utf-8") as f:
                fields = next(csv.reader(f), None)
        self._f = open(path, mode, newline="", encoding="utf-8")
        self._w: csv.DictWriter | None = csv.DictWriter(self._f, fieldnames=fields) if fields else None

    @classmethod
    def append(cls, path: Path) -> "CsvLog":
        """Continue an existing CSV (a resumed life) without repeating the header."""
        return cls(path, mode="a")

    def row(self, **values: Any) -> None:
        if self._w is None:
            self._w = csv.DictWriter(self._f, fieldnames=list(values))
            self._w.writeheader()
        self._w.writerow({k: _jsonable(v) for k, v in values.items()})
        self._f.flush()

    def close(self) -> None:
        self._f.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
