"""Replay the bundled fixtures and emit demo output."""

from __future__ import annotations

import json
from pathlib import Path

from .audit import append_jsonl
from .evaluator import build_audit_event, evaluate, load_fixture, verdict_to_dict

FIXTURE_NAMES = [
    "approved_issue.json",
    "unauthorized_reject.json",
    "duplicate_hold.json",
    "health_hold.json",
]


def fixture_dir() -> Path:
    return Path(__file__).resolve().parents[2] / "fixtures"


def outputs_dir() -> Path:
    return Path(__file__).resolve().parents[2] / "outputs"


def run_demo() -> dict[str, list[dict[str, object]]]:
    outputs = outputs_dir()
    outputs.mkdir(parents=True, exist_ok=True)
    audit_path = outputs / "audit_events.jsonl"
    if audit_path.exists():
        audit_path.unlink()

    verdicts: list[dict[str, object]] = []
    for fixture_name in FIXTURE_NAMES:
        bundle = load_fixture(fixture_dir() / fixture_name)
        verdict = evaluate(bundle)
        verdict_dict = verdict_to_dict(verdict)
        verdicts.append(verdict_dict)
        append_jsonl(audit_path, build_audit_event(verdict))

    demo_output = {"verdicts": verdicts}
    with (outputs / "demo_output.json").open("w", encoding="utf-8") as handle:
        json.dump(demo_output, handle, indent=2)
    return demo_output


if __name__ == "__main__":
    print(json.dumps(run_demo(), indent=2))
