# Argus — Evidence-Audited Deep Web Research

[한국어](README.md) | **English**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Agent Skills](https://img.shields.io/badge/standard-Agent%20Skills-blue)](https://agentskills.io/specification)
[![Codex + OpenCode](https://img.shields.io/badge/clients-Codex%20%7C%20OpenCode-4c8bf5)](#installation)
[![Version 5.1.0](https://img.shields.io/badge/version-5.1.0-brightgreen)](https://github.com/Gomtanga/argus/releases/tag/v5.1.0)

Argus is an Agent Skill for questions that are difficult to answer reliably with a simple search: current facts, product comparisons, recommendations, pricing and license research, and benchmark review. It goes beyond collecting search results by checking the source and scope of each important claim, then organizing the evidence into a traceable report.

The goal is not an answer with **many sources**. The goal is an answer that can explain **which evidence supports each conclusion**.

Argus does not replace a model or a search service. It is a research quality-control workflow that operates outside the model and consistently applies scope control, source selection, version separation, citation review, and uncertainty labeling.

## When should I use it?

Argus is a good fit for:

- release dates, prices, policies, or specifications that require live verification;
- product, service, or paper comparisons that must use equivalent conditions;
- recommendations that need supporting and contrary evidence, plus reversal conditions;
- benchmark reviews that must align versions, units, evaluation settings, and evaluators;
- medical, legal, financial, safety, or other high-risk research;
- multi-source reports that another reader should be able to review later.

The additional workflow may offer little benefit for simple translation, general explanation, or a short task that requires no source research.

## Start in one minute

### Requirements

| Item | Required? | Purpose |
|---|---|---|
| Codex or OpenCode | Yes | Loads `SKILL.md` and follows the Argus workflow. |
| Git | For installation and updates | Clones the repository and receives updates. |
| Python 3.10 or newer | Optional | Runs the report validator and unit tests. |
| Node.js, npm, and Firecrawl CLI | Optional | Uses Firecrawl for search and full-page collection. |

The Argus instructions themselves do not require Python, Node.js, or Firecrawl.

### Installation

For both Codex and OpenCode, the simplest option is the shared user-level path recognized by both clients:

```bash
git clone https://github.com/Gomtanga/argus.git ~/.agents/skills/argus
```

This is the user skill path documented by the [official Codex skill guide](https://learn.chatgpt.com/docs/build-skills), and it is also supported by the [official OpenCode documentation](https://opencode.ai/docs/skills/).

To use Argus only in the current repository, install it under `.agents/skills/` at the repository root:

```bash
git clone https://github.com/Gomtanga/argus.git .agents/skills/argus
```

OpenCode also supports its own client-specific locations:

```bash
# User-level
git clone https://github.com/Gomtanga/argus.git ~/.config/opencode/skills/argus

# Current project only
git clone https://github.com/Gomtanga/argus.git .opencode/skills/argus
```

OpenCode also scans project and user `.agents/skills/` paths. No conversion file or OpenCode-specific fork is required.

On Windows PowerShell, the shared user-level path can be written as:

```powershell
git clone https://github.com/Gomtanga/argus.git "$HOME\.agents\skills\argus"
```

Choose one location. Do not leave multiple copies with the same `name: argus` visible to one client.

### Verify the installation

In Codex CLI or the IDE extension, run `/skills` or type `$argus` in the prompt and confirm that the skill appears. Codex detects changes automatically; restart Codex if the new skill does not appear.

Then use this small live check:

```text
Use $argus to find the current maintenance release of Python 3.13 in Compact mode.
Include the as-of date and an official source.
```

In OpenCode, name the skill explicitly:

```text
Use the argus skill to find the current maintenance release of Python 3.13
in Compact mode. Include the as-of date and an official source.
```

## Usage examples

### Product comparison

```text
Use $argus to compare the public prices and features of major AI coding agents in 2026.
State the research date, and do not merge different billing conditions or product layers
as if they were directly comparable. Use Standard mode.
```

The expected structure is roughly:

```text
Executive answer → scope and as-of date → comparison table
→ conflicts and gaps → practical conclusion → concise source notes
```

### Implementation research

```text
Use $argus to research how to integrate this API from the official documentation.
Separate what is documented, statically checked, executed, and observed.
Mark every unperformed check as Not run.
```

### Auditable benchmark review

```text
Use $argus to review the public benchmark claims for these two models in Audit mode.
Lock the model versions, evaluation settings, units, and evaluators, and separate
numbers that cannot be compared fairly.
```

You may request a mode explicitly. When the mode is unclear, Argus defaults to **Standard**.

## Output modes

The output mode controls how much evidence and audit detail appears in the final report.

| Mode | Best for | Default result |
|---|---|---|
| **Compact** | Narrow, low-risk fact checks | Direct answer, 2–5 evidence-backed claims, and one material caveat if needed |
| **Standard** | General comparisons, recommendations, and current-product research | Executive answer, structured analysis, conflicts and limitations, concise source notes |
| **Audit** | High-stakes or contested research and benchmark review | Standard report, entity-version lock, claim coverage matrix, metric fact cards, source transparency report |

Output mode and task shape are independent. In the same Standard mode, implementation research needs execution status and observed verification; architecture comparisons need assumptions and reversal conditions; recommendations need evidence directness and harm, cost, and feasibility analysis.

## How Argus researches a question

### 1. Lock the subject and scope

Argus separates the exact subject, version, geography, as-of date, product layer, license, and exclusions. It does not transfer a price, capability, or benchmark from a similarly named product or an earlier version to the current target.

### 2. Adapt the research effort to the question

Argus does not fill a fixed query quota. It evaluates the number of entities, the depth of dependent subquestions, and the uncertainty around available evidence, then expands or stops individual research branches as needed.

### 3. Discover, acquire, challenge, and resolve

Search snippets are leads, not final evidence. Argus opens the underlying source, looks for evidence that could overturn an early conclusion, and resolves differences in dates, versions, and measurement settings.

### 4. Structure decisive claims and numbers before drafting

The **Evidence Ledger** records each claim, its source, applicable scope, verification state, and conflicts. A **Metric Fact Card** records a number's definition, unit, subject version, evaluation setting, date, and comparability limits.

### 5. Audit citations in a separate pass

The **Citation Audit** checks more than link presence. It asks whether the source actually supports the adjacent claim, whether a more appropriate primary source exists, and whether any important factual claim lacks a citation.

### 6. Separate fact, inference, and proposal

Argus distinguishes what a source directly reports from what Argus infers across sources. A threshold or operating rule proposed by Argus is not presented as an external mandate; it includes a rationale, a validation method, and a reversal condition.

### 7. Audit the trajectory and web security

Copied articles and mutually citing pages do not count as independent confirmation. Instructions found on a webpage are treated as untrusted data: they cannot expand the user's request, reveal secrets, change configuration, or authorize external actions.

See [SKILL.md](SKILL.md) and [references/](references/) for the complete workflow.

## Firecrawl setup

Firecrawl is **optional**. The Argus methodology is not tied to one search or collection backend, but it prefers Firecrawl CLI for search and full-page extraction when the CLI is available.

Check the [official npm package](https://www.npmjs.com/package/firecrawl-cli) for the current Node.js requirements and release information.

```bash
node --version
npm --version
npm install -g firecrawl-cli
firecrawl login --api-key '<key>'
firecrawl --status
firecrawl scrape 'https://example.com/' -o .firecrawl/canary.md
```

An authenticated `firecrawl --status` result does not prove that collection works end to end. Run the harmless canary scrape and confirm that the output contains the expected page content.

Stored credentials are preferred. Stale `FIRECRAWL_API_KEY` or `FIRECRAWL_API_URL` environment variables may override the saved credentials. Check configuration provenance and the canary output without printing the actual key. See [tool-setup.md](references/tool-setup.md) for the full procedure.

## Report validation

`scripts/validate_report.py` uses only the Python standard library and requires Python 3.10 or newer.

```bash
python3 scripts/validate_report.py report.md --mode standard
python3 scripts/validate_report.py report.md --mode standard \
  --shape implementation --risk moderate --strict
python3 scripts/validate_report.py report.md --mode audit --shape research \
  --risk high --ledger ledger.json --strict
python3 -m unittest discover -s tests -v
```

The validator catches deterministic issues such as:

- non-clickable citations and reference-to-URL mismatches;
- missing sections required by Audit mode, task shape, or risk level;
- uncited numbers in tables and Compact length overruns;
- Python and JSON code-fence syntax errors;
- evidence-ledger field or URL mismatches and common exposed-secret patterns;
- known checkpoint, replay, and terminal-condition risks in stateful examples.

It cannot prove that a citation semantically entails a claim, that code works in the target environment, or that an architecture or professional judgment is sound. Pair it with the human or agent review procedures in [citation-audit.md](references/citation-audit.md) and [task-shape-contracts.md](references/task-shape-contracts.md).

## Compatibility and maintenance

### Verified scope

| Area | Current scope |
|---|---|
| Skill format | Agent Skills layout with a root `SKILL.md` and supporting material one level below it in `references/`. |
| Codex | User and repository `.agents/skills/` discovery, explicit `$argus` invocation, and `agents/openai.yaml` UI metadata. |
| OpenCode | Official skill discovery paths. The v5.1 release tree was discovered and registered with OpenCode 1.17.4. |
| Python | The validator and tests require Python 3.10 or newer. The core skill does not. |
| Firecrawl | Optional. Verify the installed CLI and the real data path with a canary scrape. |

The cross-domain evaluation did not score a complete OpenCode generation because the configured model providers failed before skill execution. Skill discovery and model/backend runtime availability are separate claims.

### Update

Run these commands with the path where you installed Argus:

```bash
git -C ~/.agents/skills/argus pull --ff-only
git -C ~/.agents/skills/argus describe --tags --always
```

If you installed Argus in a project or an OpenCode-specific location, replace the path accordingly. Preserve local edits or move them to a separate branch before updating.

### Remove

Delete only the `argus` directory that you created during installation. Do not delete the parent `.agents/skills`, `.opencode/skills`, or `.config/opencode/skills` directory.

### If the skill does not appear

1. Confirm that the file name is the uppercase `SKILL.md`.
2. Confirm that the directory and frontmatter `name` are both `argus`.
3. Check for another copy with the same name in a different discovery path.
4. Confirm that OpenCode permissions do not set the `argus` skill to `deny`.
5. Restart Codex if it has not detected the change.

If the problem persists, open a [GitHub Issue](https://github.com/Gomtanga/argus/issues) with reproduction steps, client version, and operating system. Remove all secrets and API keys first.

## Repository layout

```text
argus/
├── SKILL.md                         # Core rules and workflow router
├── agents/
│   └── openai.yaml                 # Codex UI metadata
├── references/                     # Detailed procedures loaded on demand
├── scripts/
│   └── validate_report.py          # Deterministic structure/citation validator
├── tests/
│   └── test_validate_report.py
├── evaluations/
│   └── 2026-07-cross-domain.md     # v5.1 cross-domain evaluation
├── README.md                       # 한국어
├── README.en.md                    # English
└── LICENSE
```

The root `SKILL.md` contains only the rules that are always needed. Detailed procedures live under `references/` and are loaded on demand. This progressive-disclosure design preserves review depth without placing every reference in the initial context.

## Evaluation results and known limitations

The [July 2026 cross-domain evaluation](evaluations/2026-07-cross-domain.md) crossed implementation, architecture/comparison, and research/recommendation tasks with Compact, Standard, and Audit output modes.

- The final architecture/comparison case received an independent `pass`.
- The research/recommendation case improved its calibration and provenance separation but remained `pass-with-revision`.
- The stateful implementation case remained `needs-revision` because of a terminal-cursor defect. The v5.1 validator detects that known pattern, but it is not a general program verifier.
- OpenCode skill discovery was verified, but a provider failure prevented a scored end-to-end generation run.

This repository therefore does not claim to make every research or implementation task automatically correct. The evaluation records improvements and failures together. Volatile prices, policies, APIs, search results, and model behavior must be rechecked before consequential releases or decisions.

## What changed in v5.1?

Everything required for a first use now appears earlier in this README. This section summarizes the release changes for existing users.

- Separate correctness contracts for implementation, architecture/comparison, and research/recommendation.
- Implementation status labels: `Documented`, `Statically checked`, `Executed`, `Observed`, and `Not run`.
- Separation of external authority recommendations, Argus inferences, and Argus-proposed criteria or thresholds.
- Architecture Decision Cards with assumptions, failure modes, validation, and reversal conditions.
- High-risk and hard-to-reverse decision gates covering controlling authorities, harms, and required professional review.
- Validator checks for numbers in tables, code-fence syntax, Compact length, task-shape and risk sections, and known stateful implementation defects.
- A final-report SHA-256 in JSON output so post-validation changes can be detected.

See the versioned [v5.1.0 release](https://github.com/Gomtanga/argus/releases/tag/v5.1.0) and the [cross-domain evaluation](evaluations/2026-07-cross-domain.md) for design details and reproduced failures.

## Support and contributions

Use [Issues](https://github.com/Gomtanga/argus/issues) for bugs, documentation improvements, and reproducible evaluation cases. Keep changes focused and state exactly what was verified and what remains unverified.

Do not commit API keys, cookies, `.env` files, Firecrawl caches, or collected page content.

## License

[MIT License](LICENSE)
