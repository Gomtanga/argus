#!/usr/bin/env python3
"""Lint Argus Markdown reports and optional JSON evidence ledgers.

This validator catches deterministic structure, citation mapping, ledger, and
secret-leak defects. It cannot decide whether a source semantically entails a
claim; use the citation-audit protocol for that judgment.
"""

from __future__ import annotations

import argparse
import ast
import hashlib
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
ORDERED_LIST_RE = re.compile(r"^\s*\d+[.)]\s+")
TABLE_SEPARATOR_RE = re.compile(r"^\s*\|?(?:\s*:?-{3,}:?\s*\|)+\s*$")
STATEFUL_RE = re.compile(
    r"\b(?:cursor|checkpoint|watermark|resume|replay|incremental|backfill)\b|"
    r"증분|체크포인트|워터마크|재시작|재개|재처리|백필",
    re.IGNORECASE,
)
STATE_TEST_EVIDENCE_RE = re.compile(
    r"\b(?:unit\s+test|pytest|mock(?:ed)?|fixture|state[- ]transition\s+test|simulation)\b|"
    r"단위\s*테스트|모의\s*실행|상태\s*전이\s*테스트|시뮬레이션\s*(?:실행|통과)",
    re.IGNORECASE,
)
METADATA_PREFIX_RE = re.compile(
    r"^\s*(?:\*\*)?(?:기준일|기준\s*시점|조사\s*기준일|범위|조사\s*범위|"
    r"대상|질문|사용자\s*제약|입력|as[- ]of|scope|subject|question|user\s*constraint)(?:\*\*)?\s*:",
    re.IGNORECASE,
)
SECRET_PATTERNS = {
    "firecrawl-key": re.compile(r"\bfc-[A-Za-z0-9_-]{20,}\b"),
    "openai-style-key": re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b"),
    "github-token": re.compile(r"\b(?:ghp|github_pat)_[A-Za-z0-9_]{20,}\b"),
    "aws-access-key": re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
}

AUDIT_HEADINGS = {
    "scope-contract": (
        "scope contract",
        "범위 계약",
        "조사 범위",
    ),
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
        "conflicts and gaps",
        "conflict and gaps",
        "conflict log",
        "상충 정보",
        "충돌 정보",
        "상충되는 정보",
    ),
    "information-gaps": (
        "information gaps",
        "conflicts and gaps",
        "conflict and gaps",
        "정보 격차",
        "정보 공백",
        "미확인 정보",
    ),
    "source-transparency-report": (
        "source transparency report",
        "source transparency",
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

SHAPE_HEADINGS = {
    "implementation": {
        "implementation-status": (
            "implementation status",
            "execution status",
            "실행 상태",
            "구현 상태",
            "실제로 실행한 것과 한계",
            "실제 실행 vs 문서 확인",
            "실제 실행과 문서 확인",
        ),
        "verification": (
            "verification and observed result",
            "verification",
            "validation",
            "검증과 관찰 결과",
            "검증",
            "성공 확인",
        ),
        "failure-safety-rollback": (
            "failure safety and rollback",
            "failure and rollback",
            "failure handling",
            "troubleshooting",
            "실패 안전 롤백",
            "실패 및 롤백",
            "롤백",
            "트러블슈팅",
        ),
    },
    "architecture": {
        "boundary-assumptions-constraints": (
            "boundary assumptions and constraints",
            "boundary and assumptions",
            "assumptions and constraints",
            "범위 가정 제약",
            "경계 가정 제약",
            "범위와 기준",
            "scope contract",
        ),
        "decision-criteria": (
            "decision criteria",
            "quality attributes",
            "판단 기준",
            "의사결정 기준",
            "핵심 비교",
        ),
        "failure-modes-rollback": (
            "failure modes migration and rollback",
            "failure modes",
            "failure and rollback",
            "고장 모드",
            "실패 모드",
            "롤백 전략",
        ),
        "reversal-conditions": (
            "decision and reversal conditions",
            "reversal conditions",
            "sensitivity analysis",
            "권고 변경 조건",
            "결정 변경 조건",
            "민감도",
        ),
    },
    "research": {
        "scope-decision-context": (
            "scope and decision context",
            "scope and directness",
            "decision context",
            "범위 계약",
            "범위와 의사결정 맥락",
            "정책 판단",
        ),
        "evidence-directness": (
            "evidence and directness",
            "scope and directness",
            "evidence directness",
            "근거와 직접성",
            "근거 직접성",
            "환자군 중재 차이",
            "전이 가능성과 한계",
        ),
        "recommendation-provenance": (
            "recommendation provenance",
            "recommendation basis",
            "권고 출처",
            "권고 근거",
            "종합 권고",
            "최종 권고",
        ),
        "limitations-reversal": (
            "limitations transferability and reversal conditions",
            "limitations and reversal conditions",
            "limitations",
            "information gaps",
            "한계 및 변경 조건",
            "한계",
            "정보 공백",
            "충돌 정보 공백",
        ),
    },
}

STATEFUL_HEADING_ALIASES = (
    "state and replay invariants",
    "state invariants",
    "checkpoint invariants",
    "상태 재처리 불변식",
    "상태 불변식",
    "재시작 불변식",
)

HIGH_RISK_HEADINGS = {
    "authority-directness": (
        "controlling authority and directness",
        "authority and directness",
        "jurisdiction and directness",
        "evidence and directness",
        "한국 적용성",
        "관할 및 근거 직접성",
        "근거와 직접성",
        "근거 직접성",
    ),
    "harms-failure": (
        "harms and failure modes",
        "benefits harms cost and equity",
        "failure modes",
        "위해와 실패 모드",
        "이득 위해 비용",
        "화재 환기 연료 위험",
        "고장 모드",
    ),
    "review-boundary": (
        "professional review boundary",
        "expert review boundary",
        "authority having jurisdiction",
        "required reviewer",
        "전문가 검토 경계",
        "전문가 검토",
        "관할기관 확인",
        "필수 검토자",
    ),
}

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
CLAIM_KINDS = {"fact", "inference", "proposal"}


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


def normalize_heading_text(value: str) -> str:
    value = re.sub(r"[*_`#]+", "", value).strip().lower()
    value = re.sub(r"[^\w\s]+", " ", value, flags=re.UNICODE)
    return re.sub(r"\s+", " ", value).strip()


def normalized_headings(markdown: str) -> list[str]:
    """Return ATX, Setext, and bold-only section labels in normalized form."""
    headings: list[str] = []
    lines = list(visible_lines(markdown))
    for index, (_, line) in enumerate(lines):
        match = re.match(r"^\s{0,3}#{1,6}\s+(.+?)\s*#*\s*$", line)
        if not match:
            match = re.match(r"^\s{0,3}(?:\*\*|__)(.+?)(?:\*\*|__)\s*:?[ \t]*$", line)
        if match:
            headings.append(normalize_heading_text(match.group(1)))
            continue
        if index + 1 < len(lines) and re.match(r"^\s*(?:=+|-+)\s*$", lines[index + 1][1]):
            if line.strip():
                headings.append(normalize_heading_text(line))
    return headings


def has_heading(headings: list[str], aliases: Iterable[str]) -> bool:
    normalized_aliases = [normalize_heading_text(alias) for alias in aliases]
    return any(alias in heading for heading in headings for alias in normalized_aliases)


def fenced_blocks(markdown: str) -> Iterable[tuple[int, str, str]]:
    """Yield fenced code blocks as (start line, language, body)."""
    start_line = 0
    marker = ""
    language = ""
    body: list[str] = []
    for number, line in enumerate(markdown.splitlines(), start=1):
        stripped = line.lstrip()
        opening = re.match(r"^(```|~~~)\s*([^\s`]*)", stripped)
        if not marker and opening:
            marker = opening.group(1)
            language = opening.group(2).lower()
            start_line = number
            body = []
            continue
        if marker and stripped.startswith(marker):
            yield start_line, language, "\n".join(body)
            marker = ""
            language = ""
            body = []
            continue
        if marker:
            body.append(line)


def lint_code_blocks(markdown: str, shape: str | None) -> list[Issue]:
    issues: list[Issue] = []
    if shape != "implementation":
        return issues
    for start_line, language, body in fenced_blocks(markdown):
        try:
            if language in {"python", "py"}:
                ast.parse(body)
            elif language == "json":
                json.loads(body)
        except (SyntaxError, json.JSONDecodeError) as exc:
            message = getattr(exc, "msg", str(exc))
            relative_line = getattr(exc, "lineno", 1) or 1
            issues.append(
                Issue(
                    "error",
                    "CODE_SYNTAX",
                    f"{language} code fence does not parse: {message}",
                    start_line + relative_line,
                )
            )
        lowered = body.lower()
        if (
            STATEFUL_RE.search(markdown)
            and "on conflict" in lowered
            and re.search(r"updated_date\s*=\s*excluded\.updated_date", lowered)
            and not re.search(
                r"(?:where|case\s+when)[\s\S]{0,240}excluded\.updated_date",
                lowered,
            )
            and not re.search(
                r"if[\s\S]{0,240}updated_date[\s\S]{0,160}(?:continue|return)",
                lowered,
            )
        ):
            issues.append(
                Issue(
                    "warning",
                    "STALE_UPSERT",
                    "stateful upsert may let an older replay overwrite a newer record; add a version/date guard and test it",
                    start_line,
                )
            )
        if (
            STATEFUL_RE.search(markdown)
            and "checkpoint" in lowered
            and "window_start" in lowered
            and re.search(r"\bjob\s+text\s+primary\s+key\b", lowered)
            and not re.search(r"primary\s+key\s*\([^)]*window_start", lowered)
            and not re.search(
                r"job\s*=\s*f?[\"'][^\"']*\{[^}]*start[^}]*\}[^\"']*\{[^}]*end[^}]*\}",
                lowered,
            )
        ):
            issues.append(
                Issue(
                    "warning",
                    "CHECKPOINT_IDENTITY",
                    "checkpoint identity may omit the independent window; verify that concurrent and next-window jobs cannot share state",
                    start_line,
                )
            )
        if re.search(
            r"status\s*=\s*[\"']done[\"']\s+if\s+not\s+\w+\s+and\s+not\s+\w*cursor",
            lowered,
        ):
            issues.append(
                Issue(
                    "error",
                    "TERMINAL_CURSOR",
                    "completion requires both an empty page and a null cursor; verify that a non-empty terminal page cannot loop or restart",
                    start_line,
                )
            )
    return issues


def lint_markdown(
    markdown: str,
    mode: str,
    shape: str | None = None,
    risk: str = "low",
) -> tuple[list[Issue], dict[str, str]]:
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
            and not stripped.startswith(("#", ">", "<!--"))
            and not TABLE_SEPARATOR_RE.match(stripped)
            and not METADATA_PREFIX_RE.match(stripped)
            and NUMBER_RE.search(stripped)
            and not CITATION_RE.search(stripped)
        ):
            scrubbed = URL_RE.sub("", stripped)
            scrubbed = ORDERED_LIST_RE.sub("", scrubbed)
            scrubbed = re.sub(r"^\s*(?:[-*+]\s+)?(?:\*\*)?\d+\s*단계(?:\s*:\s*)?(?:\*\*)?", "", scrubbed)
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
            if not has_heading(headings, aliases):
                issues.append(
                    Issue("error", "AUDIT_SECTION", f"Audit report is missing the {code} section")
                )
        if not has_heading(headings, METRIC_HEADING_ALIASES):
            issues.append(
                Issue(
                    "warning",
                    "METRIC_SECTION",
                    "Audit report has no Metric Fact Cards section; acceptable only when no decisive numbers exist",
                )
            )

    if shape:
        for code, aliases in SHAPE_HEADINGS[shape].items():
            if not has_heading(headings, aliases):
                issues.append(
                    Issue(
                        "warning",
                        "SHAPE_SECTION",
                        f"{shape} report is missing the {code} section",
                    )
                )
        if (
            shape == "implementation"
            and STATEFUL_RE.search(markdown)
            and not has_heading(headings, STATEFUL_HEADING_ALIASES)
        ):
            issues.append(
                Issue(
                    "warning",
                    "STATEFUL_INVARIANTS",
                    "stateful implementation lacks an explicit state/replay invariants section",
                )
            )
        if (
            shape == "implementation"
            and STATEFUL_RE.search(markdown)
            and not STATE_TEST_EVIDENCE_RE.search(markdown)
        ):
            issues.append(
                Issue(
                    "warning",
                    "STATE_TEST_EVIDENCE",
                    "stateful implementation does not report a local unit, mocked, or state-transition test",
                )
            )

    if risk == "high":
        for code, aliases in HIGH_RISK_HEADINGS.items():
            if not has_heading(headings, aliases):
                issues.append(
                    Issue(
                        "warning",
                        "HIGH_RISK_SECTION",
                        f"high-risk report is missing the {code} section",
                    )
                )

    issues.extend(lint_code_blocks(markdown, shape))

    if mode == "compact" and len(markdown.split()) > 700:
        issues.append(
            Issue("warning", "COMPACT_LENGTH", "Compact report exceeds 700 whitespace-delimited tokens")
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


def lint_ledger(
    data: Any,
    ref_to_url: dict[str, str],
    mode: str,
    risk: str = "low",
) -> list[Issue]:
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
        claim_kind = claim.get("claim_kind")
        if claim_kind is not None and claim_kind not in CLAIM_KINDS:
            issues.append(Issue("error", "CLAIM_KIND", f"claim {index} has invalid claim_kind"))
        elif risk == "high" and claim.get("importance") == "decisive" and claim_kind is None:
            issues.append(
                Issue(
                    "warning",
                    "CLAIM_KIND",
                    f"high-risk decisive claim {index} should declare fact, inference, or proposal",
                )
            )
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
    parser.add_argument(
        "--shape",
        choices=("implementation", "architecture", "research"),
        help="apply task-shape structural checks",
    )
    parser.add_argument(
        "--risk",
        choices=("low", "moderate", "high"),
        default="low",
        help="apply decision-risk checks independently of output mode",
    )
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

    issues, ref_to_url = lint_markdown(markdown, args.mode, args.shape, args.risk)
    report_sha256 = hashlib.sha256(markdown.encode("utf-8")).hexdigest()
    if args.ledger:
        ledger, load_issues = load_ledger(args.ledger)
        issues.extend(load_issues)
        if ledger is not None:
            issues.extend(lint_ledger(ledger, ref_to_url, args.mode, args.risk))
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
                    "report_sha256": report_sha256,
                    "mode": args.mode,
                    "shape": args.shape,
                    "risk": args.risk,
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
