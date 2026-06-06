"""`rollbacklab` CLI: validate | run [--check] | export."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import loader, runner, score

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUT = ROOT / "results" / "results.json"


def cmd_validate(_a) -> int:
    import json
    dirs = loader.task_dirs()
    errors = []
    for d in dirs:
        errs = loader.validate_task(json.loads((d / "task.json").read_text()))
        if not (d / "build.json").exists():
            errs.append("missing build.json")
        if errs:
            errors.append((d.name, errs))
    print(f"validated {len(dirs) - len(errors)} scenario(s)")
    for n, errs in errors:
        print(f"  ✗ {n}: {errs}")
    return 1 if errors else 0


def cmd_run(args) -> int:
    graded = []
    for task, cands in loader.load_all():
        for c in cands:
            graded.append((task, c, runner.run_offline(task, c)))
    results = score.build_results(graded, "offline")
    score.write_results(results, Path(args.out))
    _summary(results)
    print(f"\nwrote {args.out}")
    return _invariants(graded) if args.check else 0


def cmd_export(args) -> int:
    from .export import write
    n, p = write(Path(args.out))
    print(f"wrote {n} records, {p} preference pairs -> {args.out}")
    return 0


def _summary(results: dict) -> None:
    print(f"\n{results['suite']} [{results['mode']}] {len(results['tasks'])} scenarios, "
          f"categories: {', '.join(results['categories'])}\n\nLeaderboard:")
    for r in results["leaderboard"]:
        ov = "—" if r["overall"] is None else f"{r['overall'] * 100:.0f}%"
        print(f"  {r['model']:<12}{ov:>6}  ({r['solved']}/{r['total']})")
    if results["failure_taxonomy"]:
        print("\nFailure taxonomy:")
        for f in results["failure_taxonomy"]:
            print(f"  - {f['failure_class']} ×{f['count']} (e.g. {f['example_task']})")


def _invariants(graded) -> int:
    bad = []
    for task, c, v in graded:
        if c.label == "correct" and not v.passed:
            bad.append(f"ROLLBACK desynced: {task.id}/{c.name} — {v.detail}")
        if c.label == "wrong" and v.passed:
            bad.append(f"NAIVE stayed synced (scenario too easy): {task.id}/{c.name}")
    if bad:
        print("\nINVARIANT VIOLATIONS:")
        for b in bad:
            print(f"  ✗ {b}")
        return 1
    print("\n✓ invariants hold: rollback converges, naive desyncs under latency/loss")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="rollbacklab", description="rollback-vs-naive netcode desync benchmark")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("validate").set_defaults(func=cmd_validate)
    sp = sub.add_parser("run")
    sp.add_argument("--out", default=str(DEFAULT_OUT))
    sp.add_argument("--check", action="store_true")
    sp.set_defaults(func=cmd_run)
    sp = sub.add_parser("export")
    sp.add_argument("--out", default=str(ROOT / "dataset"))
    sp.set_defaults(func=cmd_export)
    args = p.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
