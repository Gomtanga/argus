#!/usr/bin/env python3
"""Lint Argus Markdown reports and optional JSON evidence ledgers.

This validator catches deterministic structure, citation mapping, ledger, and
secret-leak defects. It cannot decide whether a source semantically entails a
claim; use the citation-audit protocol for that judgment.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable
from urllib.parse import urlparse


CITATION_RE = re.compile(r"\[web:(\d+)\]\((https?://[^\s)]+)\)")
BARE_CITATION_RE = re.compile(r"\[web:(\d+)\](?!\()")
NUMBER_RE = re.compile(
    r"(?<![\w/])(?:[$€£₩¥]\s*)?\d+(?:[.,]\d+)*(?:\s?(?:%|ms|s|x|×|GB|TB|MB|B|M|K|원|달러))?(?![\w/])",
    re.IGNORECASE,
)
URL_RE = re.compile(r"https?://\S+")
METADATA_PREFIX_RE = re.compile(
    r"^\s*(?:\*\*)?(?:기준일|기준\s*시점|조사\s*기준일|범위|조사\s*범위|as[- ]of|scope)(?:\*\*)?\s*:",
    re.IGNORECASE,
)
SECRET_PATTERNS = {
    "firecrawl-key": re.compile(r"\bfc-[A-Za-z0-9_-]{20,}\b"),
    "openai-style-key": re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b"),
    "github-token": re.compile(r"\b(?:ghp|github_pat)_[A-Za-z0-9_]{20,}\b"),
    "aws-access-key": re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
}

AUDIT_HEADINGS = {
    "entity-version-lock": (
        "entity-version lock",
        "entity version lock",
        "entity-version 잠금",
        "엔티티-버전",
        "엔터티-버전",
        "개체-버전",
        "대상-버전",
    ),
    "claim-coverage-matrix": (
        "claim coverage matrix",
        "주장 커버리지 매트릭스",
        "주장 범위 매트릭스",
        "주장 근거 매트릭스",
    ),
    "conflicting-information": (
        "conflicting information",
        "conflict log",
        "상충 정보",
        "충돌 정보",
        "상충되는 정보",
    ),
    "information-gaps": (
        "information gaps",
        "정보 격차",
        "정보 공백",
        "미확인 정보",
    ),
    "source-transparency-report": (
        "source transparency report",
        "출처 투명성 보고서",
        "출처 투명성",
    ),
}

METRIC_HEADING_ALIASES = (
    "metric fact card",
    "메트릭 팩트 카드",
    "지표 팩트 카드",
    "수치 근거 카드",
)

CLAIM_REQUIRED_FIELDS = {
    "claim_id",
    "claim",
    "importance",
    "entity",
    "version",
    "time_scope",
    "source_url",
    "source_role",
    "source_date",
    "accessed_at",
    "location",
    "support",
    "verification_state",
    "independence_key",
    "conflicts",
    "disposition",
    "citation_ref",
}
METRIC_REQUIRED_FIELDS = {
    "metric_id",
    "claim_id",
    "metric_name",
    "definition",
    "value",
    "unit",
    "subject",
    "version",
    "evaluation_setting",
    "measured_or_effective_at",
    "source_url",
    "source_location",
    "reported_by",
    "comparable_to",
    "caveats",
}
VERIFICATION_STATES = {"Verified", "Supported", "Anecdotal", "Unverified", "Speculative"}
DISPOSITIONS = {"keep", "qualify", "downgrade", "exclude"}


@dataclass(frozen=True)
class Issue:
    severity: str
    code: str
    message: str
    line: int | None = None

    def render(self) -> str:
        location = f"line {self.line}: " if self.line else ""
        return f"{self.severity.upper()} {self.code} {location}{self.message}"


def valid_http_url(value: Any) -> bool:
    if not isinstance(value, str):
        return False
    parsed = urlparse(value)
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def visible_lines(markdown: str) -> Iterable[tuple[int, str]]:
    """Yield non-code-fence lines while preserving original line numbers."""
    in_fence = False
    fence_marker = ""
    for number, line in enumerate(markdown.splitlines(), start=1):
        stripped = line.lstrip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            marker = stripped[:3]
            if not in_fence:
                in_fence = True
                fence_marker = marker
            elif marker == fence_marker:
                in_fence = False
                fence_marker = ""
            continue
        if not in_fence:
            yield number, line


def normalized_headings(markdown: str) -> list[str]:
    headings: list[str] = []
    for _, line in visible_lines(markdown):
        match = re.match(r"^\s{0,3}#{1,6}\s+(.+?)\s*#*\s*$", line)
        if match:
            text = re.sub(r"[*_`]+", "", match.group(1)).strip().lower()
            headings.append(text)
    return headings


def lint_markdown(markdown: str, mode: str) -> tuple[list[Issue], dict[str, str]]:
    issues: list[Issue] = []
    ref_to_url: dict[str, str] = {}
    url_to_ref: dict[str, str] = {}
    citation_count = 0

    for line_number, line in visible_lines(markdown):
        for secret_name, pattern in SECRET_PATTERNS.items():
            if pattern.search(line):
                issues.append(
                    Issue("error", "SECRET", f"possible {secret_name} exposed; value suppressed", line_number)
                )

        linked_spans: list[tuple[int, int]] = []
        for match in CITATION_RE.finditer(line):
            citation_count += 1
            ref = f"web:{match.group(1)}"
            url = match.group(2).rstrip(".,;:")
            linked_spans.append(match.span())
            if not valid_http_url(url):
                issues.append(Issue("error", "CITATION_URL", f"{ref} has an invalid URL", line_number))
                continue
            previous_url = ref_to_url.get(ref)
            if previous_url and previous_url != url:
                issues.append(
                    Issue("error", "REF_REMAP", f"{ref} maps to multiple URLs", line_number)
                )
            else:
                ref_to_url[ref] = url
            previous_ref = url_to_ref.get(url)
            if previous_ref and previous_ref != ref:
                issues.append(
                    Issue("warning", "URL_RENUMBERED", f"one URL is assigned to {previous_ref} and {ref}", line_number)
                )
            else:
                url_to_ref[url] = ref

        for match in BARE_CITATION_RE.finditer(line):
            if not any(start <= match.start() < end for start, end in linked_spans):
                issues.append(
                    Issue("error", "BARE_CITATION", f"[web:{match.group(1)}] is not a clickable link", line_number)
                )

        stripped = line.strip()
        if (
            stripped
            and not stripped.startswith(("#", "|", ">", "<!--"))
            and not METADATA_PREFIX_RE.match(stripped)
            and NUMBER_RE.search(stripped)
            and not CITATION_RE.search(stripped)
        ):
            scrubbed = URL_RE.sub("", stripped)
            scrubbed = re.sub(r"`[^`]+`", "", scrubbed)
            if NUMBER_RE.search(scrubbed):
                issues.append(
                    Issue(
                        "warning",
                        "UNCITED_NUMBER",
                        "line contains a numerical claim without an adjacent clickable citation",
                        line_number,
                    )
                )

    if citation_count == 0:
        issues.append(Issue("error", "NO_CITATIONS", "report contains no clickable [web:N](URL) citations"))

    headings = normalized_headings(markdown)
    if mode == "audit":
        for code, aliases in AUDIT_HEADINGS.items():
            if not any(any(alias in heading for alias in aliases) for heading in headings):
                issues.append(
                    Issue("error", "AUDIT_SECTION", f"Audit report is missing the {code} section")
                )
        if not any(
            any(alias in heading for alias in METRIC_HEADING_ALIASES)
            for heading in headings
        ):
            issues.append(
                Issue(
                    "warning",
                    "METRIC_SECTION",
                    "Audit report has no Metric Fact Cards section; acceptable only when no decisive numbers exist",
                )
            )

    if mode == "compact" and len(markdown.split()) > 900:
        issues.append(
            Issue("warning", "COMPACT_LENGTH", "Compact report exceeds 900 whitespace-delimited tokens")
        )

    return issues, ref_to_url


def load_ledger(path: Path) -> tuple[Any | None, list[Issue]]:
    try:
        return json.loads(path.read_text(encoding="utf-8")), []
    except FileNotFoundError:
        return None, [Issue("error", "LEDGER_MISSING", f"ledger file not found: {path}")]
    except json.JSONDecodeError as exc:
        return None, [Issue("error", "LEDGER_JSON", f"invalid JSON at line {exc.lineno}: {exc.msg}")]


def missing_fields(item: dict[str, Any], required: set[str]) -> list[str]:
    return sorted(field for field in required if field not in item or item[field] in (None, ""))


def lint_ledger(data: Any, ref_to_url: dict[str, str], mode: str) -> list[Issue]:
    issues: list[Issue] = []
    if not isinstance(data, dict):
        return [Issue("error", "LEDGER_TYPE", "ledger root must be a JSON object")]

    for field in ("as_of", "entity_locks", "claims", "metrics"):
        if field not in data:
            issues.append(Issue("error", "LEDGER_FIELD", f"ledger is missing top-level field: {field}"))

    entity_locks = data.get("entity_locks", [])
    claims = data.get("claims", [])
    metrics = data.get("metrics", [])
    if not isinstance(entity_locks, list) or not entity_locks:
        issues.append(Issue("error", "ENTITY_LOCK", "entity_locks must be a non-empty list"))
    if not isinstance(claims, list) or not claims:
        issues.append(Issue("error", "CLAIMS", "claims must be a non-empty list"))
        claims = []
    if not isinstance(metrics, list):
        issues.append(Issue("error", "METRICS", "metrics must be a list"))
        metrics = []

    claim_ids: set[str] = set()
    for index, claim in enumerate(claims, start=1):
        if not isinstance(claim, dict):
            issues.append(Issue("error", "CLAIM_TYPE", f"claim {index} must be an object"))
            continue
        missing = missing_fields(claim, CLAIM_REQUIRED_FIELDS)
        if missing:
            issues.append(
                Issue("error", "CLAIM_FIELDS", f"claim {index} is missing: {', '.join(missing)}")
            )
        claim_id = claim.get("claim_id")
        if isinstance(claim_id, str):
            if claim_id in claim_ids:
                issues.append(Issue("error", "CLAIM_DUPLICATE", f"duplicate claim_id: {claim_id}"))
            claim_ids.add(claim_id)
        state = claim.get("verification_state")
        if state not in VERIFICATION_STATES:
            issues.append(Issue("error", "CLAIM_STATE", f"claim {index} has invalid verification_state"))
        disposition = claim.get("disposition")
        if disposition not in DISPOSITIONS:
            issues.append(Issue("error", "CLAIM_DISPOSITION", f"claim {index} has invalid disposition"))
        source_url = claim.get("source_url")
        if not valid_http_url(source_url):
            issues.append(Issue("error", "CLAIM_URL", f"claim {index} has an invalid source_url"))
        citation_ref = claim.get("citation_ref")
        if isinstance(citation_ref, str):
            normalized_ref = citation_ref.removeprefix("[").removesuffix("]")
            linked_url = ref_to_url.get(normalized_ref)
            if not linked_url:
                issues.append(
                    Issue("error", "CLAIM_CITATION", f"claim {index} references {normalized_ref}, absent from report")
                )
            elif linked_url != source_url:
                issues.append(
                    Issue("error", "CLAIM_SOURCE_MISMATCH", f"claim {index} source_url differs from {normalized_ref}")
                )

    metric_ids: set[str] = set()
    for index, metric in enumerate(metrics, start=1):
        if not isinstance(metric, dict):
            issues.append(Issue("error", "METRIC_TYPE", f"metric {index} must be an object"))
            continue
        missing = missing_fields(metric, METRIC_REQUIRED_FIELDS)
        if missing:
            issues.append(
                Issue("error", "METRIC_FIELDS", f"metric {index} is missing: {', '.join(missing)}")
            )
        metric_id = metric.get("metric_id")
        if isinstance(metric_id, str):
            if metric_id in metric_ids:
                issues.append(Issue("error", "METRIC_DUPLICATE", f"duplicate metric_id: {metric_id}"))
            metric_ids.add(metric_id)
        if metric.get("claim_id") not in claim_ids:
            issues.append(Issue("error", "METRIC_CLAIM", f"metric {index} references an unknown claim_id"))
        if not valid_http_url(metric.get("source_url")):
            issues.append(Issue("error", "METRIC_URL", f"metric {index} has an invalid source_url"))

    if mode == "audit" and not metrics:
        issues.append(
            Issue(
                "warning",
                "NO_METRICS",
                "Audit ledger has no metrics; acceptable only when the report has no decisive numerical claims",
            )
        )
    return issues


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path, help="Markdown report to validate")
    parser.add_argument("--mode", choices=("compact", "standard", "audit"), default="standard")
    parser.add_argument("--ledger", type=Path, help="optional JSON evidence ledger")
    parser.add_argument("--strict", action="store_true", help="return non-zero when warnings are present")
    parser.add_argument("--json", action="store_true", help="emit machine-readable JSON")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv or sys.argv[1:])
    try:
        markdown = args.report.read_text(encoding="utf-8")
    except FileNotFoundError:
        print(f"ERROR REPORT_MISSING report file not found: {args.report}", file=sys.stderr)
        return 1

    issues, ref_to_url = lint_markdown(markdown, args.mode)
    if args.ledger:
        ledger, load_issues = load_ledger(args.ledger)
        issues.extend(load_issues)
        if ledger is not None:
            issues.extend(lint_ledger(ledger, ref_to_url, args.mode))
    elif args.mode == "audit":
        issues.append(
            Issue("warning", "LEDGER_NOT_PROVIDED", "Audit validation is stronger when --ledger is provided")
        )

    errors = sum(issue.severity == "error" for issue in issues)
    warnings = sum(issue.severity == "warning" for issue in issues)
    if args.json:
        print(
            json.dumps(
                {
                    "report": str(args.report),
                    "mode": args.mode,
                    "errors": errors,
                    "warnings": warnings,
                    "issues": [issue.__dict__ for issue in issues],
                },
                ensure_ascii=False,
                indent=2,
            )
        )
    else:
        for issue in issues:
            print(issue.render())
        print(f"Summary: {errors} error(s), {warnings} warning(s)")

    if errors:
        return 1
    if warnings and args.strict:
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
