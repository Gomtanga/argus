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
        report = "Key fc-123456789012345678901234 [web:1](https://example.org)."
        issues, _ = VALIDATOR.lint_markdown(report, "standard")
        self.assertIn("SECRET", {issue.code for issue in issues})
        self.assertNotIn("123456789012345678901234", issues[0].message)

    def test_audit_sections_are_required(self) -> None:
        issues, _ = VALIDATOR.lint_markdown(
            "# Result\nA [web:1](https://example.org).", "audit"
        )
        self.assertGreaterEqual(sum(issue.code == "AUDIT_SECTION" for issue in issues), 5)

    def test_korean_audit_headings_are_accepted(self) -> None:
        report = """# 감사 보고서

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
