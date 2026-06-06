# Plan: `netfox-rollback-lab` — Game Development (Godot 4 / Netfox)

> Status: PLANNED. Sibling to `geo-eval-forge` (reference implementation). Spec only; no code yet.

## Goal (one sentence)

A **playable Godot 4 web demo** built on server-authoritative rollback netcode, plus a **deterministic two-peer headless desync harness** that injects latency / jitter / packet-loss and *mathematically asserts convergence* — proving that AI's localhost-only netcode desyncs the instant the network is real, with a live latency slider as the showpiece.

## Why this project (pain + where AI fails + demand)

Networking is the hardest part of gamedev and Godot's high-level multiplayer leaves the hard parts to the developer: **no client-side prediction or rollback**, `MultiplayerSynchronizer` sends full property updates (bottlenecks at 32+ players), and there's no built-in matchmaking/NAT/reconnection or **network simulation** ("localhost lies to you").

**Where AI fails:** correct netcode requires reasoning about authority, latency, and desync that **does not show up in localhost testing** — so AI output *looks correct until it ships*. Models produce full-property sync with no prediction/reconciliation and get the authority model wrong; file-level assistants can't see the running game. This is a failure mode that is invisible without actually running the code under adverse network conditions.

**Demand:** G2i's "Game Scripting Developer – AI Code Evaluation" role asks for Godot/GDScript to repair AI-generated game code; the community relies on the third-party **Netfox** addon precisely because Godot ships no prediction/lag-comp.

## Design principle

**Proven, not asserted.** The reference uses Netfox's rollback stack (NetworkTime tick sync, RollbackSynchronizer prediction, server authority, reconciliation). The deliverable that *demonstrates skill* is the verifier: two headless peers run under **deterministic in-engine injected** latency/jitter/loss (no fragile `tc`/root), log authoritative-vs-predicted state per tick, and assert convergence within a tolerance. A contrast pack of naive AI netcode (full-property sync, no prediction, inverted authority) is flagged by the same harness as desyncing the moment latency is non-zero.

## Repository layout (target)

```
netfox-rollback-lab/
├── README.md  LICENSE (MIT)  LICENSE-DATA (CC BY 4.0)  SECURITY.md  CONTRIBUTING.md
├── Makefile  .gitignore  project.godot
├── addons/netfox/                      # vendored (or submodule) rollback addon
├── game/                               # the playable demo (twin-stick or platformer)
│   ├── player.gd  world.tscn  net/{authority.gd, rollback_setup.gd}
├── harness/                            # deterministic desync simulator (headless)
│   ├── sim.gd                          # in-engine latency/jitter/loss injection
│   ├── run_desync.gd                   # two-peer run -> per-tick logs -> convergence assert
│   └── candidates/{correct, wrong_no_prediction, wrong_authority}.gd
├── tools/                              # python: parse logs -> results.json + plots
│   └── analyze.py
├── results/results.json
├── tests/                              # GUT (Godot Unit Test) specs
├── web/                                # exported HTML5 build target for the dashboard
├── dashboard/                          # Next.js: embeds the web build + latency slider + charts
└── .github/workflows/{ci.yml, pages.yml}   # headless Godot CI + web export + Pages
```

## Tasks / scenarios (graded)

1. **rollback reference** — server-authoritative movement with prediction + reconciliation; converges under 0–250 ms latency + 5% loss. (golden)
2. **naive full-sync** — `MultiplayerSynchronizer` of full state, no prediction → visible desync under latency. (wrong: `desync`)
3. **wrong authority** — client treated as authority → divergence / rubber-banding. (wrong)
4. **no reconciliation** — predicts but never reconciles → drift accumulates. (wrong)

Each scenario is graded by the harness: per-tick `|authoritative − predicted|`, max divergence, and a converged/desync label with explicit tolerance.

## The 🌟 UI/UX showcase (the most memorable artifact in the set)

- **Playable Godot 4 Web (HTML5) build** embedded in the dashboard with a **live latency / jitter / packet-loss slider**: drag latency up and watch the *naive* netcode visibly desync in real time while the *rollback* version stays locked — **side by side**.
- **Analytics dashboard** (Chart.js/Plotly): per-tick authoritative-vs-predicted divergence and convergence-under-latency curves, plus a "why localhost lied" write-up.

## Toolchain notes (the hard part)

- **Headless Godot** (`godot --headless`) for the desync harness in CI; **Godot web export** (`--export-release "Web"`) for the playable demo. CI needs the matching Godot export templates (download step).
- Determinism: fixed tick rate + seeded RNG for the injected latency/loss so runs are reproducible (no wall-clock).
- The harness logs are parsed by `tools/analyze.py` into `results.json` (same schema spirit as geo-eval-forge) so the dashboard is data-driven.

## First milestone

Playable demo + deterministic two-peer headless harness + 4 scenarios + convergence assertions + `analyze.py` → results.json + GUT tests + web export + dashboard (embedded build + latency slider + charts) + CI. Prove in-session: headless harness runs, the rollback scenario converges and a naive one is labeled `desync`, and the web build exports.

## AI tier

🟢 — **no AI needed to build.** The reference, harness, and scenarios are self-contained; an optional model-eval add-on can feed an LLM's generated netcode through the same harness to label pass/desync.

## Out of scope (→ roadmap)

Matchmaking/lobby/NAT; >2-peer scale tests; the GDShader / Godot-API-drift benchmarks (separate projects); rollback for non-deterministic physics.

## Verification (end-to-end)

```
make harness      # headless two-peer desync runs -> results.json (+ plots)
make test         # GUT unit tests
make web          # export the HTML5 playable build
make dashboard    # static site: embedded game + latency slider + convergence charts
```
Success = the rollback scenario converges under injected latency/loss, every naive/ wrong-authority scenario is deterministically labeled `desync`, and the dashboard runs the playable side-by-side demo.
