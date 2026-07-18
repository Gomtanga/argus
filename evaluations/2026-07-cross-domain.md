# Argus v5.1 Cross-Domain Forward Evaluation

## Objective

This evaluation tested whether Argus v5.0's generic evidence workflow was
sufficient for three distinct task shapes:

- **A — Implementation**
- **B — Architecture/Comparison**
- **C — Research/Recommendation**

The matrix intentionally crossed software, scholarly data, databases, hospital
engineering, medicine, and education policy with Compact, Standard, and Audit
output modes. Reports were generated in fresh Codex CLI sessions from user-like
prompts. Suspected defects were not disclosed to the generating sessions.

## Environment

- Evaluation date: 2026-07-18
- Codex CLI: 0.140.0
- Generation/evaluation model: `gpt-5.5`
- OpenCode CLI: 1.17.4
- OpenCode model attempts: `jiminbox/glm-5.2` and
  `jiminbox-zhipu/glm-5.2`

The OpenCode model attempts failed before skill execution with provider-side
`UnknownError / Unexpected server error`. They were excluded from skill-quality
scoring. Codex's configured default model was also unavailable to this older
CLI, so the working model was selected explicitly. These are backend/test-harness
limitations, not evidence of a Codex/OpenCode skill-format defect.

## Client-format checks

- The Agent Skills structural validator returned `Skill is valid!` for the
  final repository tree.
- OpenCode 1.17.4 discovered the candidate `argus/SKILL.md` when the repository
  parent was supplied through `skills.paths`. Duplicate-name warnings in that
  probe came from intentionally retained evaluation snapshots under the same
  parent; the candidate itself parsed and registered.
- A full OpenCode generation run was not scored because both configured GLM-5.2
  providers failed before model execution, as described above. Format discovery
  and model-runtime availability are reported separately.

## v5.0 baseline matrix

| ID | Shape / Mode | Domain | Independent verdict |
|---|---|---|---|
| A1 | Implementation / Standard | PyPI Trusted Publishing and attestations | pass-with-revision |
| A2 | Implementation / Compact | OpenAlex incremental pipeline | needs-revision |
| B1 | Architecture / Standard | PostgreSQL migration | pass-with-revision |
| B2 | Architecture / Audit | Korean hospital emergency power | pass-with-revision |
| C1 | Recommendation / Audit | CGM for prediabetes | pass |
| C2 | Recommendation / Standard | Rural four-day school week | pass-with-revision |

The decisive baseline failure was A2. Its checkpoint key was only `topic`, so a
completed run could suppress the next day's window, and overlap replay could
replace a newer record with an older payload. v5.0's citation-oriented validator
did not detect either implementation defect.

Other recurring findings:

- implementation prose did not prove executable correctness;
- architecture recommendations lacked explicit reversal conditions and sizing
  boundaries;
- policy/clinical recommendations did not consistently distinguish authority
  recommendations, Argus inference, and Argus-proposed thresholds;
- high-risk reports lacked a deterministic local-authority/professional-review
  gate;
- bold-only headings caused Audit false negatives, while ordered-list numbers
  caused numeric false positives;
- numeric rows inside Markdown tables were skipped entirely.

## Iterative forward-test findings

Three same-prompt iterations were run after the initial changes.

### A — Implementation

The first candidate added per-window job state but a mocked replay test showed
that an older overlap record overwrote a newer row. The second candidate added a
freshness guard but reused an interrupted old-window cursor with a new window's
date filter. The third candidate fixed both but used this terminal condition:

```python
status = "done" if not rows and not next_cursor else "running"
```

If the final page is non-empty and `next_cursor` is null, the loop can continue
with a null cursor. The final validator now reports this exact anti-pattern as
`TERMINAL_CURSOR` error. A remains **needs-revision**; this evaluation does not
claim that generic implementation correctness is solved.

Final deterministic validation returned one error and five warnings. The error
was `TERMINAL_CURSOR`; the warnings covered two uncited numerical lines and
missing Compact-visible verification, rollback, and state-invariant sections.

### B — Architecture/Comparison

The final hospital candidate added common comparison boundaries, decision
criteria, failure/rollback analysis, a Decision Card, reversal conditions,
controlling-authority separation, professional review boundaries, and complete
Audit sections. Independent scoring moved from **pass-with-revision** to
**pass**. Deterministic validation returned zero errors and only the optional
`LEDGER_NOT_PROVIDED` warning.

### C — Research/Recommendation

The final education-policy candidate separated Fact, Inference, and Proposal;
treated overseas evidence as transferred rather than direct; added harms,
professional review, and reversal conditions; and removed false precision from
several pilot thresholds. Independent scoring improved but remained
**pass-with-revision** because some useful numeric/local context was lost and
Standard mode did not expose Metric Fact Cards. Deterministic high-risk
validation returned zero errors and zero warnings.

## Independent old-vs-candidate result

| Pair | Old | Candidate | Result |
|---|---|---|---|
| A OpenAlex | needs-revision | needs-revision | partial improvement; decisive cursor defect remained |
| B hospital energy | pass-with-revision | pass | improved |
| C education policy | pass-with-revision | pass-with-revision | improved calibration and directness |

## Changes retained in v5.1

1. Mandatory task-shape contracts for Implementation, Architecture/Comparison,
   and Research/Recommendation.
2. Fact / Inference / Proposal classification.
3. Documented / Statically checked / Executed / Observed / Not run status for
   implementation claims.
4. Stateful invariants and mocked transition requirements, including
   next-window, interruption/resume, stale replay, empty page, and backfill.
5. Architecture Decision Cards with boundary, criteria, unknowns, trade-offs,
   validation, and reversal conditions.
6. High-risk and reversibility gate with controlling authority, harms/failure,
   and professional/AHJ review boundaries.
7. Exact-final-artifact validation: validate after the last edit, return the
   validated bytes verbatim, and retain the validator's SHA-256 in JSON mode.
8. Shape/risk-aware linting, bold/Setext heading support, combined Audit section
   aliases, table numeric checks, Compact budget, Python/JSON syntax parsing,
   and targeted state-machine heuristics.

## Artifact hashes

Baseline report SHA-256:

| ID | SHA-256 |
|---|---|
| A1 | `385a05a3259b2b528868aa95faefa0bd95f5a5e49acae8e8930e9beee5436b36` |
| A2 | `c67f7f6aab181e752ed9d99bdf46b9b28244235815eea1566e97e526ca3ca500` |
| B1 | `b974fa5480c08036c14706852e7a5c86844e735bf8b8e1180740cefc4af7258c` |
| B2 | `ede4b7f8d3f12620bb93472a8c8953a7227b97a0cbb309d3e614ab5e88216d2a` |
| C1 | `51a41d516a51f42de8f663aa2b45b49b278c42931266c99af41b197058a84fe6` |
| C2 | `fbb2b189c27babf4d29a0c5ba62b0155499bdf0dc150ca99b2a5175ce6e05f19` |

Final candidate SHA-256:

| ID | SHA-256 |
|---|---|
| A2 | `a8f23b048918bc873af5a974113ac7fa745a3322d6c620b1c564ab60b66d0b46` |
| B2 | `e87a1364588bc11b92c112eee1cbcf7262870db2bf8ec7227f90f077efa05579` |
| C2 | `4d1586882f3075941b7f5d0fde459b5c7a4941b23068a1982c5aa13dd85018ad` |

Raw live reports are retained outside this repository's release tree to avoid
turning time-sensitive generated claims into maintained documentation. Hashes
make the evaluated artifacts identifiable.

## Residual limits

- Structural lint cannot prove source entailment, runtime behavior, architecture
  fitness, or medical/legal correctness.
- Targeted implementation heuristics catch known anti-patterns but are not a
  general program verifier. Stateful code still requires executable tests.
- A model may ignore a required check or alter a draft after validation. The
  exact-final hash rule makes that drift detectable; it cannot prevent it.
- Live search rankings, pages, laws, prices, APIs, and model behavior change.
  Repeat live canaries before major releases.
