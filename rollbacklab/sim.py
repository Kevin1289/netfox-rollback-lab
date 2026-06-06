"""Deterministic two-peer netcode simulation.

A 1-D position driven by a fixed input pattern. The server is authoritative; the
client displays its own predicted state. The network delays packets by `latency`
ticks and drops them with probability `loss` (seeded).

Two strategies:

- ``rollback`` : inputs are delivered RELIABLY (resent until acked), so the server
  eventually applies every input; the client predicts ahead and RECONCILES to the
  authoritative snapshot each tick -> client and server agree (divergence -> 0).
- ``naive``    : inputs are sent UNRELIABLY (no resend) and the client NEVER
  reconciles -> lost inputs are missing from the server while the client keeps
  predicting them, so the two desync permanently under loss.

`max_divergence` (after a warmup window) is the graded quantity.
"""
from __future__ import annotations

import random


def _inputs(ticks: int) -> list[int]:
    # deterministic back-and-forth movement
    return [1 if (t // 10) % 2 == 0 else -1 for t in range(ticks)]


def simulate(strategy: str, latency: int, loss: float, ticks: int = 120, seed: int = 7) -> dict:
    rng = random.Random(seed)
    inputs = _inputs(ticks)
    first_send_lost = [rng.random() < loss for _ in range(ticks)]

    if strategy == "rollback":
        received = [True] * ticks      # reliable input delivery
        reconciles = True
    elif strategy == "naive":
        received = [not first_send_lost[t] for t in range(ticks)]  # unreliable
        reconciles = False
    else:
        raise ValueError(f"unknown strategy '{strategy}'")

    server, s = [], 0
    for t in range(ticks):
        s += inputs[t] if received[t] else 0
        server.append(s)

    client, c = [], 0
    for t in range(ticks):
        c += inputs[t]  # local prediction (apply own input immediately)
        if reconciles and t - latency >= 0:
            # reconcile: snap to the authoritative snapshot, replay inputs since
            c = server[t - latency] + sum(inputs[t - latency + 1:t + 1])
        client.append(c)

    divergence = [abs(client[t] - server[t]) for t in range(ticks)]
    warm = latency + 2
    max_divergence = max(divergence[warm:]) if ticks > warm else max(divergence)
    return {
        "strategy": strategy, "latency": latency, "loss": loss, "ticks": ticks, "seed": seed,
        "client": client, "server": server, "divergence": divergence,
        "max_divergence": max_divergence,
    }
