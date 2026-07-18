# Evidence Ledger and Metric Fact Cards

The evidence ledger is the boundary between collection and synthesis. It prevents source prestige, repeated summaries, and model memory from silently becoming stronger evidence than they are.

## Keep source role separate from verification state

These are different questions:

- **Source role:** What relationship does this source have to the claim?
- **Verification state:** How strongly is the exact claim supported after considering all evidence?

### Source roles

| Role | Typical examples | Appropriate use |
|---|---|---|
| **Canonical primary** | official documentation, release note, price page, license text, standards body, original paper or dataset | exact facts controlled or directly reported by the source |
| **Supporting primary** | maintainer explanation, company engineering post, author talk, repository issue by owner | context, interpretation, implementation detail |
| **Independent measurement** | reproducible benchmark, audit, laboratory test, transparent survey | externally measured behavior or outcomes |
| **Responsible secondary** | expert analysis with named author, date, method, and linked sources | synthesis, criticism, discovery of primary evidence |
| **Anecdotal** | forum, social post, personal experience | qualitative leads and experience, never representative prevalence by itself |
| **Lead only** | snippet, aggregator, content farm, unattributed summary | discovery only; replace before final synthesis |

A canonical primary source can verify what a vendor announced, but not automatically prove real-world quality or independent superiority. An independent benchmark can measure one setting, but cannot define the vendor’s current price or license.
One independent evaluator is still one measurement origin; it is not an independent reproduction, multi-lab agreement, or community consensus.

### Verification states

| State | Requirement |
|---|---|
| **Verified** | direct evidence supports the exact entity, version, date, and proposition |
| **Supported** | credible evidence makes the claim reasonable, but direct confirmation is incomplete |
| **Anecdotal** | based primarily on non-representative first-hand reports |
| **Unverified** | evidence is indirect, weak, singular, inaccessible, or mismatched |
| **Speculative** | explicit inference beyond what sources report |

## Entity-Version Lock

Create one row per entity before collecting comparative facts.

| Field | Value |
|---|---|
| Canonical entity | exact official name |
| Aliases | names used in search results |
| Version/build/date | exact version or release snapshot |
| Modality | text, vision, audio, agent, embedding, etc. |
| Delivery form/surface | API, application, coding client, downloadable weights, hosted demo, paper only |
| System layer | base model, agent harness, orchestration/swarm, or end-user product feature |
| License/status | exact license or availability state |
| Excluded near-matches | related names that must not be merged |

When a source does not identify the version precisely, record that ambiguity. Do not “inherit” the latest version from surrounding context.
Do not transfer limits or capabilities between delivery surfaces, or from an orchestration layer to the base model, without direct evidence.

## Claim ledger schema

Use a table, structured scratchpad, or JSON. One row equals one atomic claim.

| Field | Purpose |
|---|---|
| `claim_id` | stable identifier such as `C01` |
| `claim` | exact atomic proposition |
| `claim_kind` | `fact`, `inference`, or `proposal` |
| `importance` | decisive, supporting, or context |
| `entity` | canonical subject |
| `version` | version/build/edition |
| `time_scope` | event, measurement, or validity date |
| `source_url` | canonical URL |
| `source_role` | role from the table above |
| `source_date` | publication/update date |
| `accessed_at` | research date |
| `location` | section, heading, page, table, figure, or lines |
| `support` | short quotation or faithful paraphrase of evidence |
| `verification_state` | Verified, Supported, Anecdotal, Unverified, or Speculative |
| `independence_key` | canonical origin used to detect copied evidence |
| `conflicts` | claim IDs or source URLs that disagree |
| `disposition` | keep, qualify, downgrade, or exclude |

Example JSON accepted by `scripts/validate_report.py`:

```json
{
  "as_of": "2030-01-15",
  "entity_locks": [
    {
      "entity": "Example Model",
      "version": "2.1",
      "delivery_form": "API",
      "excluded_near_matches": ["Example Model 2.0"]
    }
  ],
  "claims": [
    {
      "claim_id": "C01",
      "claim": "Example Model 2.1 was released on 2030-01-10.",
      "claim_kind": "fact",
      "importance": "decisive",
      "entity": "Example Model",
      "version": "2.1",
      "time_scope": "2030-01-10",
      "source_url": "https://example.org/releases/2-1",
      "source_role": "canonical_primary",
      "source_date": "2030-01-10",
      "accessed_at": "2030-01-15",
      "location": "Release notes, first paragraph",
      "support": "The release note announces version 2.1.",
      "verification_state": "Verified",
      "independence_key": "example-release-2-1",
      "conflicts": [],
      "disposition": "keep",
      "citation_ref": "web:1"
    }
  ],
  "metrics": []
}
```

### Inferences and proposals

- An `inference` cites the decisive sourced premise, uses
  `verification_state: Speculative` when evidence does not directly state the
  conclusion, and puts the reasoning boundary in `support`.
- A `proposal` may cite evidence that motivates it, but the citation must not
  imply that the source prescribed the proposal. Record rationale, validation,
  and reversal/stop conditions in `support` or an attached Decision Card.
- In high-risk work, every decisive ledger claim should include `claim_kind` so
  an authority's statement cannot be silently converted into an Argus
  recommendation.

## Metric Fact Card

Create a card for each number that could change a decision or imply a comparison.

```yaml
metric_id: M01
claim_id: C07
metric_name: ""
definition: "What exactly is measured?"
value: ""
unit: ""
subject: ""
version: ""
evaluation_setting: "dataset, split, prompting, tools, hardware, region, billing tier"
measured_or_effective_at: ""
source_url: ""
source_location: "table/figure/page/section"
reported_by: vendor | independent | secondary
comparable_to: []
caveats: []
```

### Numeric rules

- Preserve units, denominators, uncertainty intervals, and directionality.
- Distinguish list price, effective price, promotional price, and inferred cost.
- Distinguish benchmark self-reporting from independent reproduction.
- Do not compare values across different datasets, splits, tool settings, context lengths, or scoring conventions without an explicit caveat.
- Do not convert a rank in one benchmark into a general “best model” claim.
- Record whether “open” means source code, downloadable weights, permissive license, or merely public API access.

## Independence and canonical origin

Count evidence by independent origin, not URL count.

Treat sources as one origin when:

- one republishes or syndicates another;
- both quote the same press release or benchmark table;
- one is a translation or near-copy;
- several articles rely on the same unnamed report;
- a benchmark leaderboard and blog post are outputs of the same evaluator and run.

Record the relationship with `independence_key`. Multiple views of one origin can improve accessibility, but not corroboration.

## Conflict disposition

| Situation | Action |
|---|---|
| Primary sources differ by date | use exact as-of dates; explain the transition |
| Vendor and independent test differ | preserve both and compare methods |
| Same metric, different settings | do not average; explain non-comparability |
| Exact source inaccessible | mark unverified or cite an archived/officially mirrored copy with disclosure |
| Only anecdotal evidence exists | label anecdotal; do not estimate prevalence |
| Claim depends on inference | move reasoning into a clearly labeled inference |

The ledger may remain an internal artifact in Compact and Standard modes. In Audit mode, expose the decision-relevant subset as the Claim Coverage Matrix and Metric Fact Cards.
