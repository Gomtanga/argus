# Planning, Budgets, and Stopping

Use this guide after Argus is triggered and before broad searching. The objective is to spend effort where it can change the answer, not to satisfy a search-count quota.

## Scope contract

Create this compact internal contract:

```yaml
question: "What decision or understanding does the user need?"
as_of: "runtime date, requested cutoff, or historical date"
entities:
  - canonical_name: ""
    aliases: []
    version_or_edition: ""
    modality_or_deployment: ""
geography: "global or named region"
audience: ""
dimensions: []
exclusions: []
task_shape: implementation | architecture-comparison | research-recommendation
output_mode: compact | standard | audit
decision_risk: low | moderate | high
action_reversibility: easy | costly | hard
required_reviewer: "none, owner, clinician, attorney, licensed engineer, AHJ, etc."
```

If an important field is ambiguous, search briefly to determine whether the ambiguity can be resolved from context. Ask the user only when different interpretations would materially change the result.

## Complexity vector

Score each axis independently from 0 to 3.

### Breadth

- **0:** one fact about one entity.
- **1:** one entity across a few dimensions.
- **2:** several entities, alternatives, regions, or evidence classes.
- **3:** a landscape review or recommendation with many comparable branches.

### Logical nesting

- **0:** direct lookup.
- **1:** one supporting subquestion.
- **2:** several dependent subquestions or a comparison requiring normalization.
- **3:** multi-step reasoning where an early answer changes later research branches.

### Exploration

- **0:** canonical source and terminology are known.
- **1:** source location or current version needs discovery.
- **2:** terminology is unstable, evidence is scattered, or claims are disputed.
- **3:** emerging topic, weak indexing, conflicting identities, or unclear evidence availability.

Record the vector as `(breadth, nesting, exploration)`. Do not collapse it too early into one score: `(3,0,0)` benefits from parallel breadth, while `(0,3,0)` benefits from sequential dependency checks.

Risk and reversibility are separate gates, not fourth and fifth complexity axes.
A narrow legal, medical, production, or destructive question can be `(0,0,0)`
and still require high-risk controls.

## Effort policy

| Pattern | Default plan |
|---|---|
| All axes 0–1 | One research branch; Compact or Standard output |
| Any axis 2 | Explicit subquestions and targeted challenge searches |
| Any axis 3 | Branch plan, checkpoint after discovery, likely Audit output |
| Breadth 3 with independent branches | Consider parallel workers |
| Nesting 3 | Keep one orchestrator; resolve prerequisites before downstream branches |
| Exploration 3 | Spend early effort on vocabulary, entity resolution, and source mapping |
| Moderate risk or costly reversal | Add challenge evidence and an explicit rollback/reversal checkpoint |
| High risk or hard reversal | Seek controlling local authority, directness and harms evidence, and identify the required professional/AHJ review boundary |

Allocate effort by **claim importance × uncertainty × expected decision impact**. A minor background fact should not receive more verification work than the claim driving the recommendation.

## Research plan

```markdown
Research objective:
As-of date:
Entity-Version Lock:
Complexity vector: (B, N, E)
Decision risk / reversibility:
Required reviewer:

Decisive claims:
1. Fact: ...
2. Inference: ...
3. Proposal: ...

Branches:
- Canonical/current-state evidence
- Independent measurement or criticism
- Alternatives and trade-offs
- Conflict and gap resolution

Stop conditions:
- ...
```

Each branch should have a question, preferred source role, and termination condition. Avoid generic branches such as “search more.”

## Conditional multi-agent research

Use multiple workers only when branches are genuinely independent and the environment supports them. Multi-agent work increases coverage but also increases token cost, duplication, and reconciliation work.

Recommended roles:

1. **Orchestrator:** owns scope, Entity-Version Lock, branch assignments, and final conflict resolution.
2. **Evidence workers:** each owns a non-overlapping branch or entity and returns raw evidence plus an evidence ledger, not a polished combined answer.
3. **Citation auditor:** receives the draft and evidence artifacts after drafting; checks entailment, completeness, and link mapping without relying on the drafter’s confidence.

Rules:

- Give every worker the same scope contract and as-of date.
- Partition by claim family or entity, not by arbitrary query count.
- Require canonical URLs and precise source locations in handoffs.
- Deduplicate sources by canonical origin before counting corroboration.
- Do not let workers independently redefine versions or comparison metrics.
- The orchestrator must reconcile conflicts; majority vote is not evidence.

## Search loop

1. **Discover:** identify terminology, canonical sources, and likely conflict points.
2. **Acquire:** collect direct evidence for decisive claims.
3. **Challenge:** seek independent measurements, limitations, and counterexamples.
4. **Resolve:** investigate only the gaps and conflicts that remain.
5. **Reassess:** update the ledger and decide whether another pass can change the conclusion.

Prefer query diversity over superficial result volume: canonical-domain search, exact phrases, identifier/version search, paper or dataset search, and independent evaluator search.

## Stopping rules

Stop when all are true:

- every decisive claim is supported, downgraded, or explicitly excluded;
- entity/version/date boundaries are resolved or disclosed;
- meaningful conflicts and limitations are represented;
- another search is unlikely to change the conclusion;
- two consecutive targeted passes add no decision-relevant evidence;
- the selected output mode can be completed honestly.
- implementation status is not overstated and applicable state/failure
  invariants have been checked;
- architecture and recommendation proposals have validation and reversal
  conditions;
- high-risk work states the controlling-authority gap and required reviewer.

Continue when any are true:

- a decisive claim relies only on a snippet, copied summary, or inaccessible page;
- a number lacks unit, date, subject version, or evaluation setting;
- a recommendation lacks a tested alternative or trade-off;
- primary evidence should exist but has not been sought;
- sources may describe different entities or versions;
- the apparent consensus traces to one upstream source.

Search limitations are valid findings. Do not continue indefinitely just to replace an explicit information gap with weak evidence.

## Time handling

- Derive “current year,” “previous year,” and date filters from the runtime date.
- Use exact dates in the report for volatile claims.
- Distinguish publication date, event date, measurement date, and access date.
- Do not infer what an unlabeled date on a card or interface means; report it as the page’s displayed date unless the source defines it.
- A recent article quoting an old benchmark is not recent benchmark evidence.
- Historical sources remain valid for historical claims; do not reject them merely because they are old.
