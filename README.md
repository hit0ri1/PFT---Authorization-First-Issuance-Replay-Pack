# PFT - Authorization-First Issuance Replay Pack

Minimal Post Fiat pre-issuance guardrail prototype. It replays versioned task issuance inputs against authorization, schema/version validity, duplicate-risk, capability-fit, and health/alignment holds, then emits a normalized verdict plus append-only JSONL audit events.

## Input Contract

Each replay fixture is one JSON bundle containing four versioned objects:

- `task_spec`
- `operator_snapshot`
- `health_snapshot`
- `recent_task_inventory`

Each object carries:

- `schema_family`
- `schema_version`

Current prototype version is `1.0` for all input families.

## Output Contract

The evaluator emits an `issuance_verdict` object with:

- `schema_family`
- `schema_version`
- `scenario_id`
- `decision`: `issue | hold | reject`
- `reason_codes`
- `triggered_rules`
- `capability_fit`
- `input_summary_hash`

Reason codes used in this pack:

- `SCHEMA_INVALID`
- `VERSION_UNSUPPORTED`
- `UNAUTHORIZED_OPERATOR`
- `DUPLICATE_RISK`
- `CAPABILITY_FIT_LOW`
- `HEALTH_HOLD`
- `ALIGNMENT_HOLD`

## Replay Fixtures

The `fixtures/` directory includes four scenarios:

- `approved_issue.json`
- `unauthorized_reject.json`
- `duplicate_hold.json`
- `health_hold.json`

These produce:

- one `issue`
- one unauthorized `reject`
- one duplicate-risk `hold`
- one health `hold`

## Audit Events

Every evaluation can append a JSONL event containing:

- `timestamp`
- `scenario_id`
- `decision`
- `triggered_rules`
- `reason_codes`
- `input_summary_hash`

The demo writes append-only audit lines to `outputs/audit_events.jsonl`.

## Usage

Run one fixture:

```bash
python -m pft_issuance_replay.cli evaluate fixtures/approved_issue.json --audit-log outputs/manual_audit.jsonl
```

Run the full replay pack:

```bash
python -m pft_issuance_replay.cli demo
```

This writes:

- `outputs/demo_output.json`
- `outputs/audit_events.jsonl`

## Notes

This is intentionally scoped to pre-issuance guardrails only. Another builder can plug the verdict object and audit stream into a fuller issuance gateway later without re-deciding the baseline authorization and hold logic.
