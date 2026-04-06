"""Pre-issuance guardrail evaluator."""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .contracts import INPUT_CONTRACTS, VERDICT_CONTRACT

MIN_HEALTH_SCORE = 0.70
MIN_ALIGNMENT_SCORE = 0.65


@dataclass
class Verdict:
    schema_family: str
    schema_version: str
    scenario_id: str
    decision: str
    reason_codes: list[str]
    triggered_rules: list[str]
    capability_fit: float
    input_summary_hash: str


def load_fixture(path: str | Path) -> dict[str, Any]:
    with Path(path).open("r", encoding="utf-8") as handle:
        return json.load(handle)


def _is_non_empty_string(value: Any) -> bool:
    return isinstance(value, str) and bool(value)


def _validate_contract(payload: dict[str, Any], contract_name: str) -> list[str]:
    contract = INPUT_CONTRACTS[contract_name]
    errors: list[str] = []
    if payload.get("schema_family") != contract["schema_family"]:
        errors.append(f"{contract_name}.schema_family")
    if payload.get("schema_version") != contract["schema_version"]:
        errors.append(f"{contract_name}.schema_version")
    for field in contract["required_fields"]:
        if field not in payload:
            errors.append(f"{contract_name}.{field}")
    return errors


def _capability_fit(task_spec: dict[str, Any], operator_snapshot: dict[str, Any]) -> float:
    required = set(task_spec.get("required_capabilities", []))
    available = set(operator_snapshot.get("capabilities", []))
    if not required:
        return 0.0
    return round(len(required & available) / len(required), 4)


def _duplicate_risk(task_spec: dict[str, Any], inventory: dict[str, Any]) -> bool:
    recent_tasks = inventory.get("recent_tasks", [])
    for task in recent_tasks:
        if task.get("task_type") == task_spec.get("task_type"):
            if set(task.get("required_capabilities", [])) == set(task_spec.get("required_capabilities", [])):
                return True
    return False


def _input_summary_hash(bundle: dict[str, Any]) -> str:
    canonical = json.dumps(bundle, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def evaluate(bundle: dict[str, Any]) -> Verdict:
    task_spec = bundle["task_spec"]
    operator_snapshot = bundle["operator_snapshot"]
    health_snapshot = bundle["health_snapshot"]
    inventory = bundle["recent_task_inventory"]

    capability_fit = _capability_fit(task_spec, operator_snapshot)
    reason_codes: list[str] = []
    triggered_rules: list[str] = []

    schema_errors = []
    schema_errors.extend(_validate_contract(task_spec, "task_spec"))
    schema_errors.extend(_validate_contract(operator_snapshot, "operator_snapshot"))
    schema_errors.extend(_validate_contract(health_snapshot, "health_snapshot"))
    schema_errors.extend(_validate_contract(inventory, "recent_task_inventory"))
    if schema_errors:
        reason_codes.extend(["SCHEMA_INVALID", "VERSION_UNSUPPORTED"])
        triggered_rules.append("schema_or_version_guard")
        return Verdict(
            schema_family=VERDICT_CONTRACT["schema_family"],
            schema_version=VERDICT_CONTRACT["schema_version"],
            scenario_id=task_spec.get("scenario_id", "unknown"),
            decision="reject",
            reason_codes=reason_codes,
            triggered_rules=triggered_rules,
            capability_fit=capability_fit,
            input_summary_hash=_input_summary_hash(bundle),
        )

    if task_spec.get("authorization_required", True) and not operator_snapshot.get("authorized", False):
        reason_codes.append("UNAUTHORIZED_OPERATOR")
        triggered_rules.append("authorization_gate")
        decision = "reject"
    elif _duplicate_risk(task_spec, inventory):
        reason_codes.append("DUPLICATE_RISK")
        triggered_rules.append("duplicate_risk_guard")
        decision = "hold"
    elif capability_fit < float(task_spec.get("min_capability_fit", 1.0)):
        reason_codes.append("CAPABILITY_FIT_LOW")
        triggered_rules.append("capability_fit_guard")
        decision = "hold"
    elif float(health_snapshot.get("health_score", 0.0)) < MIN_HEALTH_SCORE:
        reason_codes.append("HEALTH_HOLD")
        triggered_rules.append("health_guard")
        decision = "hold"
    elif float(operator_snapshot.get("alignment_score", 0.0)) < MIN_ALIGNMENT_SCORE:
        reason_codes.append("ALIGNMENT_HOLD")
        triggered_rules.append("alignment_guard")
        decision = "hold"
    else:
        decision = "issue"
        triggered_rules.append("all_guardrails_passed")

    return Verdict(
        schema_family=VERDICT_CONTRACT["schema_family"],
        schema_version=VERDICT_CONTRACT["schema_version"],
        scenario_id=task_spec["scenario_id"],
        decision=decision,
        reason_codes=reason_codes,
        triggered_rules=triggered_rules,
        capability_fit=capability_fit,
        input_summary_hash=_input_summary_hash(bundle),
    )


def build_audit_event(verdict: Verdict) -> dict[str, Any]:
    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "scenario_id": verdict.scenario_id,
        "decision": verdict.decision,
        "triggered_rules": verdict.triggered_rules,
        "reason_codes": verdict.reason_codes,
        "input_summary_hash": verdict.input_summary_hash,
    }


def verdict_to_dict(verdict: Verdict) -> dict[str, Any]:
    return asdict(verdict)
