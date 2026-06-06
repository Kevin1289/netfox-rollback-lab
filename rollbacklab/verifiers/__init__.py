"""Verifier registry."""
from __future__ import annotations

from typing import Any, Callable

from . import convergence
from ..models import Task, Verdict

Verifier = Callable[[Task, Any, dict], Verdict]
REGISTRY: dict[str, Verifier] = {"convergence": convergence.verify}


def get_verifier(name: str) -> Verifier:
    try:
        return REGISTRY[name]
    except KeyError:
        raise KeyError(f"unknown verifier '{name}'") from None
