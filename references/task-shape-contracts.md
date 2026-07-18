# Task-Shape, Decision, and Risk Contracts

Use this guide after choosing a task shape. Output mode controls how much of the
work is shown; it does not relax the correctness contract for the selected
shape.

## Classify statements before drafting

Every decision-relevant statement is one of three kinds:

| Kind | Meaning | Required treatment |
|---|---|---|
| **Fact** | A source reports or directly demonstrates it | Cite the exact source and preserve entity, version, date, unit, and setting |
| **Inference** | Argus derives it from sourced premises | Label it as analysis or inference and show the decisive premises |
| **Proposal** | Argus designs a threshold, plan, architecture, or policy | Label it `Proposed`; give rationale, validation method, and a change/stop condition |

Do not cite a source as if it authored an Argus inference or proposal. A
reasonable uncited threshold is still a proposal, not an established standard.

## A. Implementation contract

An implementation answer is not complete merely because its commands look
plausible. It must separate documentation evidence from execution evidence.

### Status vocabulary

Use the strongest status actually achieved:

| Status | Meaning |
|---|---|
| **Documented** | Current authoritative documentation supports the syntax or behavior |
| **Statically checked** | A parser, compiler, schema validator, or dry-run accepted the artifact without performing the target change |
| **Executed** | The command or code ran in the stated environment |
| **Observed** | The expected postcondition was measured after execution |
| **Not run** | Execution was unsafe, unavailable, credential-gated, or outside scope |

Never convert `Documented` into `Executed`, or a zero exit code into `Observed`
without checking the intended postcondition. Record the environment, version,
command, and meaningful result for every execution claim.

### Required implementation checks

1. Lock runtime, operating system, dependency and API/action versions, privilege
   boundary, and destructive scope.
2. Give one minimal path first. Put optional hardening and variants after the
   verified path.
3. Keep secrets in placeholders or credential stores; never embed live values.
4. Run safe, applicable syntax, schema, unit, dry-run, or canary checks. If a
   check cannot run, say `Not run` and do not claim the artifact works.
5. Define success by an observable postcondition, not merely by command exit.
6. State failure handling, idempotence, retry boundary, and rollback. Put any
   destructive recovery behind explicit user authorization.

For stateful or incremental systems, write and test invariants before presenting
the implementation:

- job identity includes every independent partition/window;
- checkpoint and data commit atomically, or replay is safe;
- a completed window does not suppress the next scheduled window;
- high-watermark advances only after durable success;
- overlap/replay cannot replace newer state with older state;
- empty pages, duplicate events, partial writes, clock/time-zone boundaries,
  backfills, and process termination have defined outcomes.

An unavailable external API or credential does not excuse local state tests.
Replace the network boundary with fixed pages/events and run at least these
transitions when relevant:

1. the first window completes, then the next scheduled window starts;
2. interruption after one page resumes without loss or duplication;
3. a newer record followed by an older overlap/replay record does not regress
   stored state;
4. an empty page, rate-limit stop, and backfill each leave a resumable status.

Before designing a timestamp poller, check whether the provider offers a
changefeed, changefile, webhook, or documented incremental endpoint. Confirm
date-boundary inclusivity and filter syntax with an actual canary or mark them
`Not run`. A syntax-valid program is not a verified state machine.

Required semantic sections (use these headings when practical):

```markdown
## Implementation Status
## Prerequisites and Version Lock
## Implementation
## Verification and Observed Result
## Failure, Safety, and Rollback
## State and Replay Invariants  <!-- when stateful -->
```

## B. Architecture and comparison contract

Architecture facts describe components; an architecture recommendation is a
system-level inference. Preserve that boundary.

1. Define system boundary, workload, scale, dependencies, current state, and
   exclusions. Mark missing inputs that prevent sizing or final design.
2. Translate goals into quality attributes or decision criteria such as SLO,
   RPO/RTO, consistency, safety, operability, cost horizon, and migration risk.
3. Mark every criterion or threshold as **Sourced constraint**, **User
   constraint**, or **Proposed assumption**.
4. Compare alternatives under the same workload and boundary. `Unknown` is
   preferable to a score fabricated from non-comparable evidence.
5. Trace the recommendation through decisive premises: evidence -> criterion ->
   trade-off -> inference.
6. Analyze single failures, common-mode failures, degraded operation,
   observability, migration, rollback, and organizational capability.
7. State sensitivity and reversal conditions: which missing fact, threshold, or
   operational capability would change the preferred option?

Use a compact Decision Card for each decisive recommendation:

```yaml
decision: ""
boundary_and_workload: ""
decisive_criteria: []
sourced_premises: []
unknowns: []
trade_offs: []
recommendation: "Argus inference"
reversal_conditions: []
validation_before_commitment: []
```

Required semantic sections (use these headings when practical):

```markdown
## Boundary, Assumptions, and Constraints
## Decision Criteria
## Alternatives and Trade-offs
## Failure Modes, Migration, and Rollback
## Decision and Reversal Conditions
```

## C. Research and recommendation contract

A recommendation must not become stronger than the evidence merely because the
report is comprehensive.

1. Lock population/entity, intervention or option, comparator, outcomes,
   geography, time horizon, and stakeholder context where applicable.
2. Rank evidence by directness to that exact decision. Separate direct studies,
   adjacent-population evidence, mechanism evidence, and anecdote.
3. Distinguish an authority's recommendation from **Argus synthesis**. Do not use
   formal terms such as `strong`, `conditional`, or `GRADE certainty` as if a
   formal framework was applied unless the method is named and completed.
4. Balance benefits, harms, costs, feasibility, equity, and opportunity cost.
   State when a dimension lacks evidence.
5. For evidence transferred across countries, populations, products, or system
   settings, list the effect modifiers and lower confidence explicitly.
6. Label pilot duration, success thresholds, stop rules, or rollout limits as
   **Proposed** unless a cited authority defines them. Include rationale and a
   validation/revision rule.
   Do not invent a precise number merely to make a proposal look operational;
   if no loss function, baseline, power analysis, or authority supports the
   number, use a qualitative trigger or explain why the provisional value was
   chosen.
7. State what evidence would change the recommendation.

Required semantic sections (use these headings when practical):

```markdown
## Scope and Decision Context
## Evidence and Directness
## Benefits, Harms, Cost, and Equity
## Recommendation Provenance
## Limitations, Transferability, and Reversal Conditions
```

## Risk and reversibility gate

Record risk separately from breadth, logical nesting, exploration, and output
mode.

| Level | Typical consequence | Minimum escalation |
|---|---|---|
| **Low** | Informational and readily reversible | Normal shape contract |
| **Moderate** | Material time, money, production, or policy cost | Challenge search, explicit rollback or reversal condition |
| **High** | Medical, legal, financial, public safety, critical infrastructure, vulnerable populations, or hard-to-reverse production action | Canonical local authority, independent challenge evidence, directness analysis, harms/failure analysis, and expert/AHJ validation boundary |

For high-risk work:

- seek the controlling law, regulator, guideline, standard, or original study;
- keep jurisdiction and effective date locked;
- never let a local notice, vendor page, blog, or foreign standard silently
  substitute for controlling authority;
- identify who must validate the decision before action, such as a clinician,
  attorney, licensed engineer, regulator, authority having jurisdiction, or
  security owner;
- expose that requirement under `## Professional Review Boundary` (or a clear
  equivalent), rather than burying it in a caveat or matrix row;
- prefer a reversible pilot or staged commitment when decisive evidence is
  indirect;
- do not hide this work merely because the user requested Compact output.
  Research deeply, then render the smallest safe answer.

Expose these semantic sections, combining them with shape sections only when
the heading clearly names both obligations:

```markdown
## Controlling Authority and Directness
## Harms and Failure Modes
## Professional Review Boundary
```

## Output-mode discipline

- **Compact:** direct answer, two to five decisive evidence points, one minimal
  implementation path or decision, and only material caveats. Move optional
  variants out; do not append an Audit report.
- **Standard:** show the shape's main decision chain, alternatives, limitations,
  verification, and practical next step.
- **Audit:** use real Markdown `##` headings for all required sections, expose
  claim/metric coverage, and include tool limitations. Bold-only pseudo-headings
  are less portable across validators and renderers.

Before delivery, run the validator against a draft with the selected mode,
shape, and risk whenever file writes are allowed. Resolve all errors and all
shape/risk/state warnings. If the environment is read-only, perform the same
checklist manually and disclose that the script was not run.

The validated bytes are the deliverable: run the final check after every edit,
return the validated draft verbatim, and do not summarize or rewrite it after
validation. Use `--json` when an exact artifact handoff matters and retain its
`report_sha256`. Never report `0 warnings` unless that exact command output said
so for the same file, mode, shape, and risk.

Run deterministic checks where available:

```bash
python3 scripts/validate_report.py REPORT.md \
  --mode standard \
  --shape implementation \
  --risk moderate \
  --strict
```

The validator checks structure, citation mapping, selected numeric hygiene, and
some code-fence syntax. It cannot prove semantic entailment, runtime behavior,
architecture fitness, or clinical/legal correctness; those remain explicit
review steps.
