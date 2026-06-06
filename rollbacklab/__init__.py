"""netfox-rollback-lab harness (pure stdlib).

A deterministic netcode simulator that contrasts rollback (reliable input +
prediction + reconciliation) against naive (unreliable, no reconciliation) under
injected latency and packet loss. Rollback re-converges to the server's
authoritative state; naive desyncs — the failure AI's localhost-only netcode
hides until it ships. Same technique Netfox brings to Godot, made verifiable.
"""
__version__ = "0.1.0"
