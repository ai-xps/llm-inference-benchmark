# Domain Workload Catalogue

This catalogue defines candidate public sources for a domain-diverse inference and agent workload suite. It is a selection and governance register, not permission to download or redistribute every source. Re-check the current dataset card, licence, source terms and intended use at ingestion time.

## Selection rules

1. Prefer public, expert-annotated datasets with stable identifiers and clear task definitions.
2. Use small, stratified subsets first; retain split boundaries and original example IDs.
3. Store dataset name, source URL, revision/date, licence, terms, file hashes, sampling seed, selected IDs and preprocessing version.
4. Keep source text out of Git unless redistribution is explicitly permitted. Publish manifests, hashes and derived non-sensitive metrics instead.
5. Never train, tune prompts or select models against a held-out test split.
6. Treat model answers as untrusted. Domain outputs are research artefacts, not professional advice.
7. For data with unclear licence or third-party rights, use synthetic examples until reviewed.

## Candidate domains

| Domain | Candidate source | Useful workload | Initial treatment / gate |
|---|---|---|---|
| Finance | [FinQA](https://huggingface.co/datasets/ibm-research/finqa) | Numerical reasoning over financial reports, tables and explanatory evidence | Dataset card reports CC-BY-4.0. Preserve attribution; verify the actual source files and licence at pinned revision. |
| Legal / contracts | [CUAD](https://www.atticusprojectai.org/cuad/) | Clause identification, long-document extraction, evidence spans | Atticus Project reports CC-BY-4.0 for CUAD. Verify dataset package and contract-document rights separately; research only, not legal advice. |
| Biomedical research | [PubMedQA](https://pubmedqa.github.io/) | Evidence-grounded yes/no/maybe answers over abstracts | The project reports expert-labelled, unlabelled and artificial subsets. Code licence is not automatically the data licence; verify data terms and use only abstracts permitted for the intended use. |
| Software engineering | [CodeSearchNet](https://github.com/github/CodeSearchNet) | Code search, code/documentation matching, repository-scale context | Source-code licences vary by language/repository. Use only examples with a verified compatible licence; avoid redistributing raw code by default. |
| Scientific research | [arXiv API / metadata](https://info.arxiv.org/help/api/index.html) | Abstract synthesis, paper retrieval, citation-grounded comparison | Start with metadata and abstracts; respect arXiv terms and each paper's licence. Do not assume all full texts share one licence. |
| Public-sector policy | [GOV.UK publications](https://www.gov.uk/government/publications) | Long-document summarisation, policy comparison, evidence extraction | Check each publication's Open Government Licence statement and third-party content exclusions before reuse. |
| Energy / climate | [US EIA open data](https://www.eia.gov/opendata/) | Tabular time-series reasoning, unit conversion, source-grounded synthesis | Verify API terms, series metadata, update date and units; preserve source IDs and units. |
| General language / instruction | [Hugging Face dataset catalogue](https://huggingface.co/datasets) | Control workload for general instruction, summarisation and classification | Select only after licence and contamination review; document exact dataset revision and split. |

## Workload tiers

### Tier A — synthetic controlled fixtures

Create small, deterministic, domain-shaped records for:
- financial statements with known arithmetic;
- contract clauses with synthetic parties and dates;
- research abstracts with known evidence spans;
- software functions and docstrings written for the experiment;
- public-policy passages with explicit source references;
- energy tables with known units and calculations;
- synthetic clinical terminology pairs.

These fixtures are safe for smoke tests, regression tests and orchestration debugging. They are not evidence of real-world generalisation.

### Tier B — licensed public subsets

For each domain, select a small subset from a verified source. Record exact split, IDs, hashes, licence, citation and sampling method. Do not blend datasets into one undifferentiated corpus: retain domain labels and per-domain results.

### Tier C — heterogeneous retrieval corpus

Create a local index over the approved Tier B subsets with metadata filters, source provenance and document boundaries. Evaluate:
- retrieval recall@k and precision@k where labels exist;
- evidence-span recall;
- citation validity and source attribution;
- cross-document synthesis;
- context-window and retrieval-cost trade-offs;
- performance under distractor documents and conflicting sources.

### Tier D — multi-agent workflows

Use separate roles with bounded tool schemas:
- analyst: extract relevant facts;
- verifier: recompute numerical claims or check evidence spans;
- researcher: retrieve source material;
- critic: identify unsupported assertions and conflicts;
- synthesiser: produce a cited response;
- human reviewer: approve, correct or reject.

Measure the inference system separately from task correctness. Record every tool call and agent hand-off. Use deterministic tools for arithmetic and retrieval rather than asking an LLM to invent calculations.

## Evaluation contract

For each domain, define a task-specific metric before running models. Examples:
- finance: exact numeric match with tolerance, calculation trace validity and evidence support;
- legal: clause extraction precision/recall/F1 and evidence-span overlap;
- biomedical research: label accuracy and evidence support, with no clinical recommendations;
- software: retrieval MRR/Recall@k and test execution for generated patches;
- scientific research: citation correctness, claim support and contradiction detection;
- public sector: source-grounded extraction and temporal validity;
- energy: numerical accuracy, unit correctness and provenance.

Do not compare raw accuracy across domains as if tasks were equivalent. Report per-domain metrics and denominators.

## First release recommendation

Start with four diverse domains rather than eight shallow integrations:
1. FinQA (finance).
2. CUAD (legal contracts).
3. CodeSearchNet with licence-filtered examples (software).
4. A small arXiv metadata/abstract corpus with per-paper licence checks (scientific research).

Add PubMedQA, public-sector and energy workloads after the ingestion and licence workflow is established. Healthcare is one domain among several, not the organising assumption for this benchmark.
