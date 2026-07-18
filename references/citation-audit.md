# Citation Audit Protocol

A citation audit checks claim-evidence fit, not just whether links exist. Run it after drafting and before final delivery.

## Citation contract

- Use clickable Markdown: `[web:1](https://canonical.example/path)`.
- Place the citation immediately after the smallest claim span it supports.
- Reuse the same reference ID for the same canonical URL.
- Do not assign one reference ID to multiple URLs.
- Cite the source itself, not a search result page or an AI-generated summary.
- Prefer deep links to the exact release note, documentation page, paper, dataset, or table.
- If a source supports only part of a sentence, split the sentence or add separate citations.
- Do not attach a citation to an Argus-designed threshold, architecture, or
  policy in a way that implies the source prescribed it. Label the proposal and
  cite only its factual premises.

## Atomic claim pass

Break compound sentences when they contain independently verifiable propositions.

Weak:

```markdown
Model X is open-weight, cheaper, faster, and better at coding [web:1](https://example.org).
```

Better:

```markdown
The vendor publishes Model X weights under License Y [web:1](https://example.org/license).
Its current API price is Z in Region R [web:2](https://example.org/pricing).
An independent evaluation measured latency under Setting S [web:3](https://example.org/test); that result does not establish universal speed leadership.
```

## Five audit dimensions

Score each decisive claim:

1. **Entailment:** the source states or directly demonstrates the claim.
2. **Completeness:** the claim’s important qualifiers are supported.
3. **Source-role fit:** the source is appropriate for this kind of claim.
4. **Identity fit:** entity, version, date, region, unit, and setting match.
5. **Link integrity:** URL is accessible/canonical and reference mapping is consistent.

Also classify the claim as **Fact**, **Inference**, or **Proposal**. For
implementation claims, record whether the artifact was merely **Documented**,
**Statically checked**, **Executed**, or **Observed**. Citation correctness does
not establish runtime correctness.

Use `pass`, `qualify`, `replace`, or `remove` as the disposition. A source can be trustworthy yet fail entailment for a particular claim.

## Dedicated auditor workflow

When an independent worker is available, provide only:

- the original question and scope contract;
- the draft report;
- the evidence ledger or raw source artifacts;
- this audit protocol.

Ask the auditor to return:

```markdown
| Claim | Citation | Entailment | Completeness | Identity fit | Action |
|---|---|---|---|---|---|
```

Do not tell the auditor which claims the drafter considered strong. The final synthesizer decides how to apply findings, but must not silently dismiss a failed entailment check.

## Completeness pass

Find externally verifiable assertions that lack citations, especially:

- dates and “latest/current” status;
- prices, percentages, rankings, and benchmark values;
- feature, compatibility, license, and availability claims;
- adoption, prevalence, safety, or performance claims;
- quotations and named positions;
- causal statements;
- recommendations whose premises depend on external facts.

Common knowledge and clearly labeled analysis may not need citations. When in doubt, either cite, qualify as analysis, or remove.

## Source-role fit examples

| Claim | Preferred evidence |
|---|---|
| Current product capability | official documentation or release notes |
| Current price | official price page for the relevant region/tier |
| License/open-weight status | license text and official artifact repository |
| Benchmark score | original benchmark report/table; independent reproduction when available |
| Real-world reliability | transparent independent tests and scoped case studies |
| Popularity/adoption | defined primary metrics or representative survey |
| Community experience | clearly labeled first-hand reports from multiple independent communities |

## Conflict and correction rules

- If the citation supports a weaker claim, weaken the prose; do not stretch the source.
- If a dynamic source changed after collection, use an archived snapshot or disclose the access date.
- For volatile leaderboards and model catalogs, preserve the access date and, when permitted, a snapshot or content hash that makes the cited state reproducible.
- If two citations ultimately trace to the same source, treat them as one origin.
- If no source supports the claim, move it to Information Gaps or omit it.
- Never fabricate a URL, title, page number, quotation, or access result.

## Automated lint

Run:

```bash
python3 scripts/validate_report.py REPORT.md --mode standard
python3 scripts/validate_report.py REPORT.md --mode audit --shape research \
  --risk high --ledger LEDGER.json
```

The script catches structural and mapping defects. It cannot judge semantic entailment; a human or model audit must still open and inspect decisive sources.
