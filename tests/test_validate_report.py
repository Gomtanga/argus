from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "validate_report", ROOT / "scripts" / "validate_report.py"
)
assert SPEC and SPEC.loader
VALIDATOR = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = VALIDATOR
SPEC.loader.exec_module(VALIDATOR)


def valid_claim(url: str = "https://example.org/release") -> dict:
    return {
        "claim_id": "C01",
        "claim": "Example Model 2.1 was released.",
        "importance": "decisive",
        "entity": "Example Model",
        "version": "2.1",
        "time_scope": "2030-01-10",
        "source_url": url,
        "source_role": "canonical_primary",
        "source_date": "2030-01-10",
        "accessed_at": "2030-01-15",
        "location": "Release notes",
        "support": "The release note announces version 2.1.",
        "verification_state": "Verified",
        "independence_key": "example-release-2-1",
        "conflicts": [],
        "disposition": "keep",
        "citation_ref": "web:1",
    }


def valid_metric() -> dict:
    return {
        "metric_id": "M01",
        "claim_id": "C01",
        "metric_name": "Release count",
        "definition": "Number of releases in the cited note",
        "value": 1,
        "unit": "release",
        "subject": "Example Model",
        "version": "2.1",
        "evaluation_setting": "official release log",
        "measured_or_effective_at": "2030-01-10",
        "source_url": "https://example.org/release",
        "source_location": "Release notes",
        "reported_by": "vendor",
        "comparable_to": [],
        "caveats": [],
    }


def valid_ledger() -> dict:
    return {
        "as_of": "2030-01-15",
        "entity_locks": [
            {
                "entity": "Example Model",
                "version": "2.1",
                "delivery_form": "API",
                "excluded_near_matches": ["Example Model 2.0"],
            }
        ],
        "claims": [valid_claim()],
        "metrics": [valid_metric()],
    }


AUDIT_REPORT = """# Audit report

## Scope Contract
The report covers the entity locked below [web:1](https://example.org/release).

## Entity-Version Lock
Example Model 2.1 is the subject [web:1](https://example.org/release).

## Metric Fact Cards
The release log contains one release [web:1](https://example.org/release).

## Claim Coverage Matrix
All decisive claims are mapped.

## Conflicting Information
No conflict was found.

## Information Gaps
No material gap was found.

## Source Transparency Report
The official release note is the canonical source.
"""


class MarkdownLintTests(unittest.TestCase):
    def test_valid_standard_report(self) -> None:
        issues, mapping = VALIDATOR.lint_markdown(
            "# Result\n\nThe release is confirmed [web:1](https://example.org/release).\n",
            "standard",
        )
        self.assertFalse([issue for issue in issues if issue.severity == "error"])
        self.assertEqual(mapping["web:1"], "https://example.org/release")

    def test_as_of_metadata_does_not_trigger_numeric_warning(self) -> None:
        report = (
            "# Result\n\n"
            "**기준일:** 2030-01-15\n\n"
            "Confirmed [web:1](https://example.org/release).\n"
        )
        issues, _ = VALIDATOR.lint_markdown(report, "standard")
        self.assertNotIn("UNCITED_NUMBER", {issue.code for issue in issues})

    def test_bare_citation_is_error(self) -> None:
        issues, _ = VALIDATOR.lint_markdown("A claim [web:1].", "standard")
        self.assertIn("BARE_CITATION", {issue.code for issue in issues})

    def test_reference_cannot_map_to_two_urls(self) -> None:
        report = (
            "A [web:1](https://example.org/a).\n"
            "B [web:1](https://example.org/b).\n"
        )
        issues, _ = VALIDATOR.lint_markdown(report, "standard")
        self.assertIn("REF_REMAP", {issue.code for issue in issues})

    def test_secret_is_suppressed_and_rejected(self) -> None:
        fake_key = "fc-" + ("1" * 24)
        report = f"Key {fake_key} [web:1](https://example.org)."
        issues, _ = VALIDATOR.lint_markdown(report, "standard")
        self.assertIn("SECRET", {issue.code for issue in issues})
        self.assertNotIn(fake_key, issues[0].message)

    def test_audit_sections_are_required(self) -> None:
        issues, _ = VALIDATOR.lint_markdown(
            "# Result\nA [web:1](https://example.org).", "audit"
        )
        self.assertGreaterEqual(sum(issue.code == "AUDIT_SECTION" for issue in issues), 5)

    def test_korean_audit_headings_are_accepted(self) -> None:
        report = """# 감사 보고서

## 범위 계약
대상과 범위.
## 엔티티-버전 잠금
대상 [web:1](https://example.org/release).
## 지표 팩트 카드
지표 설명.
## 주장 근거 매트릭스
주장 설명.
## 상충 정보
없음.
## 정보 격차
없음.
## 출처 투명성 보고서
공식 출처.
"""
        issues, _ = VALIDATOR.lint_markdown(report, "audit")
        self.assertNotIn("AUDIT_SECTION", {issue.code for issue in issues})
        self.assertNotIn("METRIC_SECTION", {issue.code for issue in issues})

    def test_bold_and_combined_audit_headings_are_accepted(self) -> None:
        report = """**Scope Contract**

**Entity-Version Lock**
Target [web:1](https://example.org/release).

**Metric Fact Cards**
No decisive numbers.

**Claim Coverage Matrix**
All claims mapped.

**Conflicting Information / Information Gaps**
No material conflict or gap.

**Source Transparency**
Canonical release note.
"""
        issues, _ = VALIDATOR.lint_markdown(report, "audit")
        self.assertNotIn("AUDIT_SECTION", {issue.code for issue in issues})
        self.assertNotIn("METRIC_SECTION", {issue.code for issue in issues})

    def test_ordered_list_marker_is_not_a_numeric_claim(self) -> None:
        report = (
            "# Result\n\n"
            "Confirmed [web:1](https://example.org/release).\n\n"
            "1. Check the logs.\n2. Verify the postcondition.\n"
        )
        issues, _ = VALIDATOR.lint_markdown(report, "standard")
        self.assertNotIn("UNCITED_NUMBER", {issue.code for issue in issues})

    def test_uncited_numeric_table_cell_is_checked(self) -> None:
        report = """# Result

Background [web:1](https://example.org/release).

| Metric | Value |
|---|---:|
| Success | 95% |
"""
        issues, _ = VALIDATOR.lint_markdown(report, "standard")
        self.assertIn("UNCITED_NUMBER", {issue.code for issue in issues})

    def test_compact_length_budget_is_enforced(self) -> None:
        report = "[web:1](https://example.org/release) " + ("word " * 701)
        issues, _ = VALIDATOR.lint_markdown(report, "compact")
        self.assertIn("COMPACT_LENGTH", {issue.code for issue in issues})

    def test_complete_implementation_shape_sections_pass(self) -> None:
        report = """# Result

## Implementation Status
Documented; Not run in the target environment.

## Verification and Observed Result
Run a safe canary and inspect the postcondition.

## Failure, Safety, and Rollback
Stop and restore the prior configuration.

Source [web:1](https://example.org/release).
"""
        issues, _ = VALIDATOR.lint_markdown(
            report, "standard", shape="implementation"
        )
        self.assertNotIn("SHAPE_SECTION", {issue.code for issue in issues})

    def test_stateful_implementation_requires_invariants(self) -> None:
        report = """# Result

## Implementation Status
Documented.
## Verification
Check the cursor after resume.
## Failure and Rollback
Retry safely.
Source [web:1](https://example.org/release).
"""
        issues, _ = VALIDATOR.lint_markdown(
            report, "standard", shape="implementation"
        )
        self.assertIn("STATEFUL_INVARIANTS", {issue.code for issue in issues})
        self.assertIn("STATE_TEST_EVIDENCE", {issue.code for issue in issues})

    def test_python_code_fence_syntax_is_checked_for_implementation(self) -> None:
        report = """# Result

## Implementation Status
Statically checked.
## Verification
Parse the code.
## Failure and Rollback
Do not run invalid code.

```python
def broken(:
    pass
```

Source [web:1](https://example.org/release).
"""
        issues, _ = VALIDATOR.lint_markdown(
            report, "standard", shape="implementation"
        )
        self.assertIn("CODE_SYNTAX", {issue.code for issue in issues})

    def test_stateful_upsert_without_freshness_guard_is_flagged(self) -> None:
        report = """# Result

## Implementation Status
Statically checked.
## Verification
Use a replay test.
## Failure and Rollback
Retry safely.
## State and Replay Invariants
An older replay must not replace newer state.

```python
sql = "insert into works values (?, ?)\\non conflict(id) do update set updated_date=excluded.updated_date"
```

Source [web:1](https://example.org/release).
"""
        issues, _ = VALIDATOR.lint_markdown(
            report, "standard", shape="implementation"
        )
        self.assertIn("STALE_UPSERT", {issue.code for issue in issues})

    def test_checkpoint_window_identity_is_flagged(self) -> None:
        report = """# Result

## Implementation Status
Statically checked.
## Verification
Replay each window.
## Failure and Rollback
Resume from the cursor.
## State and Replay Invariants
Each backfill window has independent state.

```python
sql = "create table checkpoints(job text primary key, window_start text, cursor text)"
```

Source [web:1](https://example.org/release).
"""
        issues, _ = VALIDATOR.lint_markdown(
            report, "standard", shape="implementation"
        )
        self.assertIn("CHECKPOINT_IDENTITY", {issue.code for issue in issues})

    def test_guarded_upsert_and_composite_job_are_not_flagged(self) -> None:
        report = """# Result

## Implementation Status
Statically checked.
## Verification
Mocked state-transition test passed.
## Failure and Rollback
Resume from the cursor.
## State and Replay Invariants
Each backfill window has independent state.

```python
job = f"daily:{topic}:{start_day}:{end_day}"
schema = "create table checkpoints(job text primary key, window_start text, cursor text)"
if old_updated_date and incoming_updated_date < old_updated_date:
    return
sql = "insert into works values (?, ?)\\non conflict(id) do update set updated_date=excluded.updated_date"
```

Source [web:1](https://example.org/release).
"""
        issues, _ = VALIDATOR.lint_markdown(
            report, "standard", shape="implementation"
        )
        codes = {issue.code for issue in issues}
        self.assertNotIn("STALE_UPSERT", codes)
        self.assertNotIn("CHECKPOINT_IDENTITY", codes)

    def test_terminal_cursor_condition_is_flagged(self) -> None:
        report = """# Result

## Implementation Status
Statically checked.
## Verification
Mocked state-transition test covers the final page.
## Failure and Rollback
Resume safely.
## State and Replay Invariants
The final page terminates.

```python
status = "done" if not rows and not next_cursor else "running"
```

Source [web:1](https://example.org/release).
"""
        issues, _ = VALIDATOR.lint_markdown(
            report, "standard", shape="implementation"
        )
        self.assertIn("TERMINAL_CURSOR", {issue.code for issue in issues})
        self.assertTrue(
            any(issue.code == "TERMINAL_CURSOR" and issue.severity == "error" for issue in issues)
        )

    def test_high_risk_report_requires_review_boundary(self) -> None:
        report = """# Result

## Controlling Authority and Directness
Authority [web:1](https://example.org/release).
## Harms and Failure Modes
Material harm is possible.
"""
        issues, _ = VALIDATOR.lint_markdown(report, "standard", risk="high")
        messages = [issue.message for issue in issues if issue.code == "HIGH_RISK_SECTION"]
        self.assertTrue(any("review-boundary" in message for message in messages))

    def test_complete_architecture_shape_sections_pass(self) -> None:
        report = """# Decision

## Boundary, Assumptions, and Constraints
The workload is locked.
## Decision Criteria
Availability and reversibility control the choice.
## Failure Modes, Migration, and Rollback
Single and common-mode failures are covered.
## Decision and Reversal Conditions
New workload evidence can reverse the choice.
Source [web:1](https://example.org/release).
"""
        issues, _ = VALIDATOR.lint_markdown(
            report, "standard", shape="architecture"
        )
        self.assertNotIn("SHAPE_SECTION", {issue.code for issue in issues})

    def test_complete_research_shape_sections_pass(self) -> None:
        report = """# Recommendation

## Scope and Decision Context
The target population is locked.
## Evidence and Directness
Direct and transferred evidence are separate.
## Recommendation Provenance
This is Argus synthesis.
## Limitations, Transferability, and Reversal Conditions
New direct evidence can reverse the recommendation.
Source [web:1](https://example.org/release).
"""
        issues, _ = VALIDATOR.lint_markdown(report, "standard", shape="research")
        self.assertNotIn("SHAPE_SECTION", {issue.code for issue in issues})


class LedgerLintTests(unittest.TestCase):
    def test_valid_audit_ledger(self) -> None:
        report_issues, mapping = VALIDATOR.lint_markdown(AUDIT_REPORT, "audit")
        ledger_issues = VALIDATOR.lint_ledger(valid_ledger(), mapping, "audit")
        errors = [
            issue for issue in report_issues + ledger_issues if issue.severity == "error"
        ]
        self.assertEqual(errors, [])

    def test_claim_source_mismatch_is_error(self) -> None:
        _, mapping = VALIDATOR.lint_markdown(AUDIT_REPORT, "audit")
        ledger = valid_ledger()
        ledger["claims"][0]["source_url"] = "https://example.org/different"
        issues = VALIDATOR.lint_ledger(ledger, mapping, "audit")
        self.assertIn("CLAIM_SOURCE_MISMATCH", {issue.code for issue in issues})

    def test_high_risk_decisive_claim_requires_claim_kind(self) -> None:
        _, mapping = VALIDATOR.lint_markdown(AUDIT_REPORT, "audit")
        issues = VALIDATOR.lint_ledger(valid_ledger(), mapping, "audit", risk="high")
        self.assertIn("CLAIM_KIND", {issue.code for issue in issues})

    def test_cli_accepts_valid_audit_artifacts(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            report_path = Path(directory) / "report.md"
            ledger_path = Path(directory) / "ledger.json"
            report_path.write_text(AUDIT_REPORT, encoding="utf-8")
            ledger_path.write_text(json.dumps(valid_ledger()), encoding="utf-8")
            result = VALIDATOR.main(
                [str(report_path), "--mode", "audit", "--ledger", str(ledger_path)]
            )
        self.assertEqual(result, 0)


if __name__ == "__main__":
    unittest.main()
