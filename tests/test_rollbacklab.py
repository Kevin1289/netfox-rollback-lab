"""Sim unit tests + the offline invariant (rollback converges, naive desyncs)."""
from __future__ import annotations

import pytest

from rollbacklab import loader, runner
from rollbacklab.sim import simulate


def test_rollback_converges_under_loss():
    r = simulate("rollback", latency=6, loss=0.3, ticks=120, seed=1)
    assert r["max_divergence"] == 0
    assert r["client"] == r["server"]


def test_naive_desyncs_under_loss():
    r = simulate("naive", latency=6, loss=0.3, ticks=120, seed=1)
    assert r["max_divergence"] > 0


def test_naive_stays_synced_without_loss():
    # with no packet loss even naive agrees with the server (this is "localhost")
    r = simulate("naive", latency=6, loss=0.0, ticks=120, seed=1)
    assert r["max_divergence"] == 0


def test_deterministic():
    a = simulate("naive", latency=4, loss=0.25, ticks=80, seed=42)
    b = simulate("naive", latency=4, loss=0.25, ticks=80, seed=42)
    assert a["divergence"] == b["divergence"]


@pytest.mark.parametrize("task,cand",
                         [(t, c) for t, cands in loader.load_all() for c in cands],
                         ids=lambda x: getattr(x, "id", getattr(x, "name", "")))
def test_offline_invariant(task, cand):
    v = runner.run_offline(task, cand)
    if cand.label == "correct":
        assert v.passed, f"{task.id}/{cand.name} (rollback) should converge: {v.detail}"
    elif cand.label == "wrong":
        assert not v.passed, f"{task.id}/{cand.name} (naive) should desync: {v.detail}"
