"""Versioned input and output contract definitions."""

from __future__ import annotations

INPUT_CONTRACTS = {
    "task_spec": {
        "schema_family": "task_spec",
        "schema_version": "1.0",
        "required_fields": [
            "schema_family",
            "schema_version",
            "scenario_id",
            "task_id",
            "task_type",
            "required_capabilities",
            "min_capability_fit",
        ],
    },
    "operator_snapshot": {
        "schema_family": "operator_snapshot",
        "schema_version": "1.0",
        "required_fields": [
            "schema_family",
            "schema_version",
            "operator_id",
            "authorized",
            "capabilities",
            "alignment_score",
            "reputation_score",
        ],
    },
    "health_snapshot": {
        "schema_family": "health_snapshot",
        "schema_version": "1.0",
        "required_fields": [
            "schema_family",
            "schema_version",
            "node_id",
            "health_score",
            "status",
        ],
    },
    "recent_task_inventory": {
        "schema_family": "recent_task_inventory",
        "schema_version": "1.0",
        "required_fields": [
            "schema_family",
            "schema_version",
            "window_id",
            "recent_tasks",
        ],
    },
}

VERDICT_CONTRACT = {
    "schema_family": "issuance_verdict",
    "schema_version": "1.0",
    "decision_enum": ["issue", "hold", "reject"],
    "reason_codes": [
        "SCHEMA_INVALID",
        "VERSION_UNSUPPORTED",
        "UNAUTHORIZED_OPERATOR",
        "DUPLICATE_RISK",
        "CAPABILITY_FIT_LOW",
        "HEALTH_HOLD",
        "ALIGNMENT_HOLD",
    ],
}
