"""A strategy passes iff the client stays converged with the server (max divergence
within tolerance) under the scenario's latency + packet loss."""
from __future__ import annotations

from typing import Any

from ..models import Task, Verdict


def verify(task: Task, produced: Any, params: dict) -> Verdict:
    if not isinstance(produced, dict) or "max_divergence" not in produced:
        return Verdict(False, 0.0, "no simulation result", 0.0)
    tol = task.scenario.get("tolerance", 0.5)
    md = produced["max_divergence"]
    ok = md <= tol
    detail = (f"converged: max divergence {md} ≤ tol {tol}" if ok
              else f"DESYNC: max divergence {md} > tol {tol} under "
                   f"{task.scenario['latency']}-tick latency / {int(task.scenario['loss'] * 100)}% loss")
    return Verdict(ok, 1.0 if ok else 0.0, detail, md)
