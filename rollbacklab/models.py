"""Core dataclasses."""
from __future__ import annotations

from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Any


@dataclass
class Verdict:
    passed: bool
    score: float
    detail: str
    max_divergence: float = 0.0

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class Candidate:
    name: str
    label: str          # "correct" (rollback) | "wrong" (naive)
    strategy: str = ""
    produced: Any = None
    failure_class: str | None = None
    description: str = ""


@dataclass
class Task:
    id: str
    title: str
    category: str
    difficulty: str
    prompt: str
    scenario: dict = field(default_factory=dict)
    dir: Path | None = None


@dataclass
class Result:
    task_id: str
    category: str
    candidate: str
    label: str
    failure_class: str | None
    verdict: Verdict

    def to_dict(self) -> dict:
        d = asdict(self)
        d["verdict"] = self.verdict.to_dict()
        return d
