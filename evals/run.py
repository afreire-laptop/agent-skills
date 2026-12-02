#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["pydantic==2.13.5"]
# ///
"""Evaluation runner for the skills in skills/, one eval suite at a time.

Run with `uv run evals/run.py` (Python 3.10+); Pydantic is the one dependency.
Every subcommand takes --skill, the skill whose suite in evals/suites/ to use
(default: technical-writing).
Drives the `claude` and `codex` CLIs with whatever login they already have, so
no API keys are needed.

Subcommands:
  lint      validate the skill's frontmatter and the eval data files
  selftest  check the graders: references pass every check, raw inputs fail some
  generate  run each case under conditions A (no guidance), B (short rule),
            C (skill) for N trials per harness
  check     apply the deterministic checks in cases.json to every output
  judge     blind LLM grading of each (case, trial) group by a two-family panel
  triggers  measure whether the skill's description triggers on the queries
            in triggers.json
  report    aggregate everything into report.md / report.json with gates
  all       generate, check, judge, triggers, report
  calibrate write a blind packet of judged groups for the human judge check

Runs are resumable: finished units are skipped, failed ones are retried.
See evals/README.md for the protocol and the meaning of each metric.
"""

from __future__ import annotations

import argparse
import datetime as dt
import sys
from collections.abc import Callable, Mapping

from runner.commands import (
    cmd_calibrate, cmd_check, cmd_generate, cmd_judge, cmd_lint, cmd_report, cmd_selftest, cmd_triggers,
)
from runner.io import has_skill, has_suite
from runner.models import CONDITIONS, HARNESSES, HarnessOptions

DEFAULT_SKILL = "technical-writing"


def suite_name(value: str) -> str:
    if not has_suite(value):
        raise argparse.ArgumentTypeError(f"no eval suite at evals/suites/{value}/")
    return value


def skill_names(value: str) -> list[str]:
    names = [s for s in value.split(",") if s]
    unknown = [s for s in names if not has_skill(s)]
    if unknown:
        raise argparse.ArgumentTypeError(f"no skill at skills/{unknown[0]}/SKILL.md")
    return names


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    parsers = [sub.add_parser("lint", help="validate the skill and eval data"),
               sub.add_parser("selftest", help="check the graders against reference solutions and raw inputs")]
    for name in ("generate", "check", "judge", "triggers", "report", "all"):
        p = sub.add_parser(name)
        parsers.append(p)
        p.add_argument("--run-id", default=dt.datetime.now().strftime("%Y%m%d-%H%M%S"))
        p.add_argument("--harness", default="claude,codex", type=lambda s: s.split(","))
        p.add_argument("--cases", default="all", help="comma-separated case names or ids")
        p.add_argument("--conditions", default="A,B,C", type=lambda s: s.split(","))
        p.add_argument("--trials", type=int, default=3)
        p.add_argument("--jobs", type=int, default=4)
        p.add_argument("--judge-harness", default="panel", choices=["panel", "cross", *HARNESSES])
        p.add_argument("--trigger-runs", type=int, default=3)
        p.add_argument("--trigger-timeout", type=int, default=180)
        p.add_argument("--with-skills", default=[], type=skill_names,
                       help="comma-separated skills from skills/ to link next to the skill in trigger runs")
        p.add_argument("--timeout", type=int, default=600, help="seconds per generation or judge call")
        p.add_argument("--claude-model")
        p.add_argument("--claude-effort")
        p.add_argument("--codex-model")
        p.add_argument("--codex-effort")
        p.add_argument("--judge-effort", help="reasoning effort for judge calls (either harness)")
    p = sub.add_parser("calibrate", help="write a blind packet for the human judge check")
    p.add_argument("--run-id", required=True)
    p.add_argument("--harness", default="claude", choices=HARNESSES, help="writer whose groups to sample")
    p.add_argument("--groups", type=int, default=5)
    p.add_argument("--trials", type=int, default=3)
    parsers.append(p)
    for p in parsers:
        p.add_argument("--skill", default=DEFAULT_SKILL, type=suite_name,
                       help=f"the skill whose eval suite to use (default: {DEFAULT_SKILL})")
    args = parser.parse_args(argv)
    if args.command == "calibrate":
        return args
    for value in getattr(args, "harness", []):
        if value not in HARNESSES:
            parser.error(f"unknown harness {value}")
    for value in getattr(args, "conditions", []):
        if value not in CONDITIONS:
            parser.error(f"unknown condition {value}")
    return args


# Commands that need no harness options, and the steps of a run, in the order `all` runs them.
COMMANDS: Mapping[str, Callable[[argparse.Namespace], int]] = {
    "lint": cmd_lint, "selftest": cmd_selftest, "calibrate": cmd_calibrate,
}
STEPS: Mapping[str, Callable[[argparse.Namespace, HarnessOptions], object]] = {
    "generate": cmd_generate,
    "check": lambda args, _: cmd_check(args),
    "judge": cmd_judge,
    "triggers": cmd_triggers,
    "report": lambda args, _: cmd_report(args),
}


def main(argv: list[str]) -> int:
    args = parse_args(argv)
    if args.command in COMMANDS:
        return COMMANDS[args.command](args)
    opts = HarnessOptions(claude_model=args.claude_model, claude_effort=args.claude_effort,
                          codex_model=args.codex_model, codex_effort=args.codex_effort, timeout=args.timeout)
    for step in (STEPS if args.command == "all" else [args.command]):
        STEPS[step](args, opts)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
