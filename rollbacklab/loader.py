"""Load scenarios (task.json) and candidates (build.json); run the sim per candidate."""
from __future__ import annotations

import json
from pathlib import Path

from . import sim
from .models import Candidate, Task

ROOT = Path(__file__).resolve().parent.parent
TASKS_DIR = ROOT / "tasks"
_REQUIRED = ["id", "title", "category", "difficulty", "prompt", "scenario"]
_CATEGORIES = {"latency", "packet-loss", "combined"}


def validate_task(data: dict) -> list[str]:
    errs = [f"missing '{k}'" for k in _REQUIRED if k not in data]
    if data.get("category") not in _CATEGORIES:
        errs.append(f"category '{data.get('category')}' not in {sorted(_CATEGORIES)}")
    sc = data.get("scenario", {})
    if not all(k in sc for k in ("latency", "loss")):
        errs.append("scenario must have latency + loss")
    return errs


def task_dirs() -> list[Path]:
    if not TASKS_DIR.exists():
        return []
    return sorted(p for p in TASKS_DIR.iterdir() if (p / "task.json").exists())


def load_task(task_dir: Path) -> Task:
    data = json.loads((task_dir / "task.json").read_text())
    errs = validate_task(data)
    if errs:
        raise ValueError(f"{task_dir.name}/task.json invalid: {errs}")
    return Task(id=data["id"], title=data["title"], category=data["category"],
                difficulty=data["difficulty"], prompt=data["prompt"],
                scenario=data["scenario"], dir=task_dir)


def _run_sim(task: Task, strategy: str) -> dict:
    sc = task.scenario
    return sim.simulate(strategy, latency=sc["latency"], loss=sc["loss"],
                        ticks=sc.get("ticks", 120), seed=sc.get("seed", 7))


def load_candidates(task: Task) -> list[Candidate]:
    bp = task.dir / "build.json"
    if not bp.exists():
        return []
    data = json.loads(bp.read_text())
    out = []
    for c in data.get("candidates", []):
        out.append(Candidate(name=c["name"], label=c["label"], strategy=c["strategy"],
                             produced=_run_sim(task, c["strategy"]),
                             failure_class=c.get("failure_class"), description=c.get("description", "")))
    return out


def load_all() -> list[tuple[Task, list[Candidate]]]:
    return [(t, load_candidates(t)) for d in task_dirs() for t in [load_task(d)]]
