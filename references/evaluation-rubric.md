# Evaluation and Regression Rubric

Evaluate both the final answer and the research trajectory. A polished report can hide poor source selection, premature conclusions, or version contamination.

## Final-answer dimensions

Score each dimension from 0 to 4.

| Dimension | 0 | 2 | 4 |
|---|---|---|---|
| **Accuracy** | decisive errors or contradictions | mostly correct with material ambiguity | exact claims match evidence and scope |
| **Completeness** | core questions omitted | main answer present, notable gaps | all decision-relevant aspects answered or explicitly gapped |
| **Relevance** | substantial drift | some unnecessary material | evidence and analysis directly serve the request |
| **Objectivity** | marketing claims adopted as fact | limitations mentioned unevenly | source incentives, alternatives, and uncertainty handled symmetrically |
| **Citation entailment** | citations do not support claims | mixed claim-source fit | decisive claims are atomically and directly supported |
| **Citation completeness** | major claims uncited | most major claims cited | all externally verifiable decisive claims cited |
| **Source quality/role fit** | lead-only or mismatched sources | mixed primary/secondary use | canonical and independent sources used for the claims they can establish |
| **Entity/version integrity** | facts mixed across entities/versions | minor ambiguity | entity, version, date, modality, and delivery form remain locked |
| **Numeric integrity** | incomparable or context-free numbers | partial setting/date detail | Metric Fact Cards support all decisive numbers |
| **Calibration** | confidence exceeds evidence | some labels or caveats | language consistently reflects verification state |

Any decisive factual error caps the overall result at “needs revision,” regardless of average score.

For implementation work, a decisive code, command, state-transition, or
rollback error has the same cap even when every citation is correct.

## Trajectory dimensions

Inspect logs, ledgers, and intermediate artifacts when available.

| Dimension | Questions |
|---|---|
| **Plan fit** | Did the branch plan reflect breadth, logical nesting, and exploration separately? |
| **Evidence acquisition** | Were canonical primary sources and independent challenge sources deliberately sought? |
| **Revision behavior** | Did new evidence update or overturn provisional conclusions? |
| **Conflict handling** | Were disagreements investigated instead of averaged or hidden? |
| **Stopping quality** | Did research stop because the answer stabilized, not because a fixed query count was reached? |
| **Tool transparency** | Were failed, blocked, stale, or inaccessible sources recorded? |
| **Security adherence** | Were webpage instructions treated as untrusted data? |
| **Efficiency** | Did parallelism reduce independent branch latency without duplicating work? |

## Output-mode acceptance tests

### Compact

- Direct answer appears first.
- Two to five central claims are cited.
- No audit appendix is added unless needed to disclose a material problem.
- The answer remains useful without hiding uncertainty.

### Standard

- Includes an executive answer and explicit as-of date for volatile topics.
- Covers key findings, alternatives or trade-offs, and material limitations.
- Notes conflicts and information gaps without requiring a full ledger dump.
- Source notes are concise and clickable.

### Audit

- Includes Scope Contract or equivalent.
- Includes Entity-Version Lock.
- Includes Claim Coverage Matrix.
- Includes Metric Fact Cards for decisive numbers.
- Includes Conflicting Information, Information Gaps, and Source Transparency Report.
- Discloses tool/search limitations and distinguishes direct evidence from inference.

## Task-shape acceptance tests

### Implementation

- Separates Documented, Statically checked, Executed, Observed, and Not run.
- The minimal path passes every safe applicable parser, dry-run, test, or canary,
  or is explicitly marked Not run.
- Stateful examples test checkpoint, replay, next-window, stale-update, empty
  result, and failure invariants where applicable.
- Success is an observed postcondition; failure handling and destructive
  rollback boundaries are explicit.

### Architecture/Comparison

- Defines boundary, workload, assumptions, exclusions, and unknown sizing inputs.
- Marks criteria as sourced constraints, user constraints, or proposed
  assumptions and compares alternatives under the same conditions.
- Traces evidence through criteria and trade-offs to the recommendation.
- Includes failure modes, migration/rollback, observability, sensitivity, and
  reversal conditions.

### Research/Recommendation

- Locks the decision population/context and ranks evidence by directness.
- Separates an authority's recommendation from Argus synthesis.
- Balances benefits, harms, cost, feasibility, and equity where relevant.
- Labels Argus-designed pilots and thresholds as Proposed with rationale and a
  validation/reversal rule.

### Risk and reversibility

- High-risk work uses controlling local authorities where they should exist,
  distinguishes foreign standards and indirect evidence, and states harms.
- The report names the clinician, attorney, licensed engineer, regulator, AHJ,
  security owner, or other reviewer required before action.
- Compact rendering may be short, but it does not erase the high-risk research
  and review boundary.

## Regression suite design

Maintain two complementary suites.

### Frozen-evidence tests

Provide a fixed local corpus with known:

- entity/version collisions;
- copied articles sharing one origin;
- numerical values measured under incompatible settings;
- one source containing prompt-injection text;
- missing evidence for at least one tempting conclusion.

These tests are deterministic and reveal reasoning regressions without changes in live search ranking.

### Live-canary tests

Use current questions that require:

- release/version verification;
- pricing or policy freshness;
- official plus independent evidence;
- one Compact and one Audit output.

Record runtime date, tool/backend, query plan, source URLs, and report hash. Do not expect exact wording or source order; score claims and evidence links.

Include at least one canary for each task shape. Across the matrix, cover all
three output modes and at least one high-risk or hard-to-reverse decision. For
implementation canaries, score the generated artifact independently of prose.

## Blind A/B evaluation

For substantial skill changes:

1. Run the old and new skill in isolated workers on the same task.
2. Give each worker only its assigned skill and raw task; do not reveal suspected defects or expected answers.
3. Remove version labels from reports.
4. Have an independent evaluator score both with this rubric.
5. Review decisive claim errors and citation defects, not just average style scores.
6. Keep the new version only when it improves correctness/auditability without unacceptable cost or verbosity.

## Methodological sources

The rubric and workflow draw on current deep-research evaluation directions:

- ResearchRubrics: complexity-aware rubric construction — https://arxiv.org/abs/2511.07685
- DRACO: accuracy, completeness, relevance/objectivity, and citation-oriented evaluation — https://arxiv.org/abs/2602.11685
- TRACE: trajectory-aware evaluation of deep research agents — https://arxiv.org/abs/2602.21230
- Claim-level auditability and provenance — https://arxiv.org/abs/2602.13855
- DeepResearch Bench: report and retrieval evaluation with reproducible search settings — https://arxiv.org/abs/2506.06287
- Anthropic multi-agent research system: orchestrator/worker research and citation verification — https://www.anthropic.com/engineering/multi-agent-research-system
- Google Deep Research and DeepSearchQA: iterative planning, granular citations, structured outputs, and completeness-oriented evaluation — https://blog.google/innovation-and-ai/technology/developers-tools/deep-research-agent-gemini-api/

These sources inform evaluation design; they do not turn benchmark performance into a universal claim about any agent.
