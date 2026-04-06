"""CLI for the issuance replay pack."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .audit import append_jsonl
from .demo_runner import run_demo
from .evaluator import build_audit_event, evaluate, load_fixture, verdict_to_dict


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="pft-issuance-replay")
    subparsers = parser.add_subparsers(dest="command", required=True)

    eval_parser = subparsers.add_parser("evaluate", help="Evaluate one replay fixture.")
    eval_parser.add_argument("fixture", type=Path)
    eval_parser.add_argument("--audit-log", type=Path)

    subparsers.add_parser("demo", help="Run all bundled replay fixtures.")
    return parser


def main() -> int:
    args = build_parser().parse_args()

    if args.command == "evaluate":
        bundle = load_fixture(args.fixture)
        verdict = evaluate(bundle)
        verdict_dict = verdict_to_dict(verdict)
        if args.audit_log:
            append_jsonl(args.audit_log, build_audit_event(verdict))
        print(json.dumps(verdict_dict, indent=2))
        return 0

    if args.command == "demo":
        print(json.dumps(run_demo(), indent=2))
        return 0

    raise RuntimeError(f"Unhandled command: {args.command}")
