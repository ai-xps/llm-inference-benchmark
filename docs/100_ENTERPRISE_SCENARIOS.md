# 100 Enterprise Scenarios — Local Model Constellation

**Programme:** AI-XPS M5 Max Local AI Systems Lab  
**Date:** 25 December 2026  
**Status:** research hypotheses and evaluation catalogue; no scenario below is claimed as measured or deployed.

## How to read this catalogue

Each scenario specifies a plausible task, a model/tool chain and a forecast fit. The scores are **prior hypotheses** to prioritise experiments, not efficacy measurements, benchmark scores, or promises of business impact.

- **Efficacy (1–5):** expected ability of the proposed model/tool chain to perform the task correctly when operated within the stated boundaries.
- **Effectiveness (1–5):** expected usefulness of the whole workflow, considering integration, latency, human effort and the operational outcome.
- **Confidence (H/M/L):** confidence in the forecast before local validation.
- **Evidence required:** task-specific metric(s) that must be measured before the score can be promoted to an evidence-backed result.
- **S001–S100:** stable scenario IDs for the benchmark registry and report linking.

The model-role shorthand is defined in [the model constellation catalogue](LOCAL_MODEL_CATALOGUE_AND_CONSTELLATION.md):
- **F** = fast router/coordinator (R01–R04; e.g. small Granite 4, FunctionGemma for narrow routing, Qwen3-8B).
- **A** = deep/general analyst (R05–R08; e.g. Gemma4 12B/26B/31B, Qwen3.8 27B, Qwen4 35B A3B).
- **C** = coding specialist (R09–R13; e.g. Qwen3-Coder 30B, Qwen3-Coder-Next, Devstral Small 2, selected larger coders).
- **V** = vision/document specialist (R14–R17; e.g. LFM3-VL-2B, Gemma4, Qwen3.8, Qwen4, Devstral Small 2).
- **E** = embedding/retrieval specialist (R18–R20; e.g. Qwen3-Embedding, BGE-M3, EmbeddingGemma plus lexical retrieval).
- **X** = independent critic/verifier using a different family when practical.
- **T** = deterministic tool such as Python, SQL, schema validator, test runner, OCR engine, SAST, policy engine or optimiser.
- **H** = human review/approval. This is mandatory for material, sensitive or state-changing outcomes.
- **ASR** = an audio transcription service, separately selected and benchmarked.

## Scenario map


## A. Private knowledge, enterprise search and research

| ID | Scenario | Model/tool orchestration | Expected efficacy / effectiveness / confidence | Evidence required |
|---|---|---|---|---|
| S001 | Internal policy question answering | `F→E→A→X` | **4/5 · 4/5 · M** | Recall@k, answer support, citation validity, abstention |
| S002 | Cross-project decision history synthesis | `F→E→A→X→H` | **4/5 · 5/5 · M** | Decision provenance, conflict recall, reviewer time |
| S003 | Technical runbook retrieval | `F→E→A→T` | **5/5 · 5/5 · H** | Runbook hit rate, correct procedure selection, source freshness |
| S004 | Contractual obligation lookup | `F→E→V/A→X→H` | **4/5 · 4/5 · M** | Clause recall, exact source span, human confirmation |
| S005 | Multi-document policy comparison | `F→E→A→X→H` | **4/5 · 4/5 · M** | Coverage of differences, contradiction detection, citations |
| S006 | Research literature landscape review | `F→E→A→X→H` | **4/5 · 4/5 · M** | Claim-level citation support, duplicate retrieval, expert review |
| S007 | Multilingual knowledge search | `F→E(Qwen3-Embedding/BGE-M3)→A` | **4/5 · 4/5 · M** | Cross-language Recall@k, language preservation, groundedness |
| S008 | Personal project knowledge assistant | `F→E→R03 generalist→X` | **4/5 · 5/5 · M** | Task completion, stale-memory rate, correct project routing |
| S009 | Policy change impact analysis | `F→E→A→T(diff)→X→H` | **4/5 · 4/5 · M** | Affected-section recall, temporal validity, analyst acceptance |
| S010 | Evidence pack and briefing generation | `F→E→A→X→H` | **4/5 · 5/5 · M** | Evidence coverage, citation resolution, preparation time |

## B. Software engineering and developer productivity

| ID | Scenario | Model/tool orchestration | Expected efficacy / effectiveness / confidence | Evidence required |
|---|---|---|---|---|
| S011 | Repository architecture explanation | `F→E→C→X` | **4/5 · 4/5 · M** | Symbol/path accuracy, reviewer agreement, latency |
| S012 | Small bug diagnosis | `F→C→T(tests/logs)→X` | **4/5 · 4/5 · M** | Root-cause hit rate, patch test pass, false fixes |
| S013 | Multi-file feature implementation proposal | `F→C→T→X→H` | **4/5 · 4/5 · M** | Acceptance tests passed, diff review, regressions |
| S014 | Unit test generation | `F→C→T(test runner)→X` | **4/5 · 5/5 · M** | Mutation score delta, valid assertions, false positives |
| S015 | Legacy code refactoring | `F→E→C→T→X→H` | **4/5 · 4/5 · M** | Behavior preservation, tests, maintainability review |
| S016 | Dependency upgrade impact analysis | `F→E→C→T(SBOM/tests)→H` | **4/5 · 4/5 · M** | Breaking-change recall, compatibility, vulnerability scan |
| S017 | API client generation from OpenAPI | `F→C→T(schema/tests)→X` | **5/5 · 5/5 · H** | Schema conformance, integration test success, omissions |
| S018 | CI failure triage | `F→E→C→T(log parser)→H` | **4/5 · 5/5 · M** | Failure localization, repair time, false diagnosis |
| S019 | Code review for security defects | `F→C→X(other family)→T(SAST)→H` | **3/5 · 4/5 · M** | Precision/recall against labelled findings, false reassurance |
| S020 | Documentation and changelog from diff | `F→C→T(git diff)→X→H` | **5/5 · 5/5 · H** | Fact accuracy against diff, coverage, maintainer acceptance |

## C. Documents, contracts and visual information

| ID | Scenario | Model/tool orchestration | Expected efficacy / effectiveness / confidence | Evidence required |
|---|---|---|---|---|
| S021 | Invoice field extraction | `F→V→T(schema/arith)→H` | **4/5 · 5/5 · M** | Field F1, arithmetic consistency, review corrections |
| S022 | Purchase order matching | `F→V→E→T(match rules)→H` | **4/5 · 4/5 · M** | Line-item match precision, amount/date agreement |
| S023 | Scanned form classification | `F→R15 small VLM→V if uncertain` | **4/5 · 5/5 · M** | Class recall, routing error, page throughput |
| S024 | Contract clause extraction | `F→V/A→T(schema)→X→H` | **4/5 · 4/5 · M** | Clause precision/recall, span overlap, reviewer sign-off |
| S025 | Contract renewal date and notice window extraction | `F→V→T(date rules)→H` | **4/5 · 5/5 · M** | Date exactness, timezone/calendar rule validity |
| S026 | Technical diagram explanation | `F→V→A→X` | **3/5 · 4/5 · L** | Component/edge accuracy, grounding to diagram regions |
| S027 | Spreadsheet screenshot transcription | `F→V→T(reconcile totals)→H` | **3/5 · 4/5 · L** | Cell accuracy, merged-cell errors, total reconciliation |
| S028 | PDF report summarisation with page citations | `F→V/OCR→E→A→X→H` | **4/5 · 4/5 · M** | Page citation correctness, omission and hallucination rate |
| S029 | Document version comparison | `F→V/OCR→T(diff)→A→H` | **4/5 · 5/5 · M** | Changed-clause recall, false changes, reviewer time |
| S030 | Identity document validation assistance | `F→V→T(format/expiry checks)→H` | **2/5 · 2/5 · L** | Field consistency only; never identity/fraud decision |

## D. Finance, accounting and commercial operations

| ID | Scenario | Model/tool orchestration | Expected efficacy / effectiveness / confidence | Evidence required |
|---|---|---|---|---|
| S031 | Financial report numeric extraction | `F→E→A→T(Python)→X→H` | **4/5 · 4/5 · M** | Exact numeric values, units, period and source span |
| S032 | Budget vs actual variance explanation | `F→E→T(SQL/Python)→A→X→H` | **4/5 · 5/5 · M** | Calculation reproducibility, explanation support, analyst time |
| S033 | Cash-flow scenario narrative | `F→T(model)→A→X→H` | **3/5 · 3/5 · L** | Formula correctness and assumption disclosure; not advice |
| S034 | Invoice duplicate candidate screening | `F→E→T(deterministic match)→H` | **4/5 · 5/5 · M** | Duplicate precision/recall and review workload |
| S035 | Expense policy pre-check | `F→E→T(policy rules)→X→H` | **4/5 · 4/5 · M** | Rule match, citation, human override rate |
| S036 | Financial table question answering | `F→E→T(Python)→A→X` | **4/5 · 4/5 · M** | Numeric exact match, calculation trace, source provenance |
| S037 | Commercial proposal comparison | `F→V/E→A→X→H` | **4/5 · 4/5 · M** | Requirement coverage, cost normalization, reviewer agreement |
| S038 | Procurement spend categorisation | `F→R01/R04→T(taxonomy)→H` | **4/5 · 5/5 · M** | Macro-F1, uncertainty calibration, correction rate |
| S039 | Supplier risk evidence pack | `F→E→A→X→H` | **3/5 · 3/5 · L** | Source freshness, factual support, human review |
| S040 | Pricing/discount recommendation draft | `F→T(margin rules)→A→H` | **2/5 · 2/5 · L** | Constraint compliance and human acceptance; no autonomous pricing |

## E. IT operations, security and resilience

| ID | Scenario | Model/tool orchestration | Expected efficacy / effectiveness / confidence | Evidence required |
|---|---|---|---|---|
| S041 | Alert deduplication and clustering | `F→E→R01→T(cluster)` | **4/5 · 5/5 · M** | Cluster purity, duplicate reduction, missed incidents |
| S042 | Runbook-grounded incident triage | `F→E→A→T(read-only)→H` | **4/5 · 5/5 · M** | Severity accuracy, source support, time-to-triage |
| S043 | Log anomaly explanation | `F→E→A→T(query)→X` | **3/5 · 4/5 · M** | Anomaly localization, false diagnosis, operator rating |
| S044 | Vulnerability report prioritisation | `F→E→C/A→T(CVE/SBOM)→H` | **3/5 · 4/5 · M** | CVE mapping, exploitability evidence, triage precision |
| S045 | Security policy control mapping | `F→E→A→X→H` | **4/5 · 4/5 · M** | Control mapping precision, evidence links, auditor review |
| S046 | Phishing email analysis assistance | `F→R01→A→T(header/url checks)→H` | **3/5 · 4/5 · M** | Detection recall, false positives, analyst verification |
| S047 | Cloud configuration review | `F→C/A→T(IaC scanner)→X→H` | **3/5 · 4/5 · M** | Misconfiguration recall, scanner confirmation, safe diff |
| S048 | Incident postmortem first draft | `F→E→A→X→H` | **4/5 · 5/5 · M** | Timeline consistency, source attribution, author edits |
| S049 | Backup/recovery runbook rehearsal | `F→E→A→T(sandbox simulation)→H` | **3/5 · 4/5 · L** | Step coverage, recovery objective attainment, no live write |
| S050 | Firewall/IAM/host containment action | `F→E→A→H (no model execution)` | **2/5 · 1/5 · L** | Human decision only; zero autonomous state changes |

## F. Data engineering, analytics and platform work

| ID | Scenario | Model/tool orchestration | Expected efficacy / effectiveness / confidence | Evidence required |
|---|---|---|---|---|
| S051 | Natural-language to read-only SQL | `F→C/R12→T(SQL parser/read-only DB)→X` | **4/5 · 4/5 · M** | Query execution correctness, ACL tests, row match |
| S052 | ETL pipeline documentation | `F→C→T(schema/tests)→X` | **5/5 · 5/5 · H** | Column lineage accuracy, doc completeness, maintainer acceptance |
| S053 | Data quality rule proposal | `F→E→A→T(profiling)→H` | **4/5 · 4/5 · M** | Rule precision, false alarms, defect detection |
| S054 | Schema drift explanation | `F→T(diff)→C/A→H` | **4/5 · 5/5 · M** | Changed-field detection, downstream impact recall |
| S055 | Data lineage mapping | `F→E→C→T(query parser)→X` | **3/5 · 4/5 · L** | Lineage edge precision/recall, traceability |
| S056 | Dashboard narrative generation | `F→T(aggregates)→A→X→H` | **4/5 · 5/5 · M** | Metric fidelity, period/unit accuracy, reviewer edits |
| S057 | Experiment result explanation | `F→T(stats code)→A→X→H` | **4/5 · 4/5 · M** | Statistical result consistency, uncertainty disclosure |
| S058 | Feature engineering hypothesis generation | `F→A→T(notebook experiment)→H` | **3/5 · 3/5 · L** | Out-of-sample uplift, leakage checks, reproducibility |
| S059 | Model monitoring alert explanation | `F→E→A→T(metrics)→H` | **4/5 · 5/5 · M** | Alert classification, root cause, operator acceptance |
| S060 | Data catalog metadata enrichment | `F→E→R22 graph extraction→T(schema)→H` | **4/5 · 4/5 · M** | Metadata completeness, precision, owner approval |

## G. Science, healthcare research and public sector

| ID | Scenario | Model/tool orchestration | Expected efficacy / effectiveness / confidence | Evidence required |
|---|---|---|---|---|
| S061 | Scientific abstract retrieval | `F→E→A→X` | **4/5 · 4/5 · M** | Recall@k, citation accuracy, expert relevance |
| S062 | Research paper comparison | `F→E→A→X→H` | **4/5 · 4/5 · M** | Claim-source linkage, methods comparison, researcher review |
| S063 | Evidence gap identification | `F→E→A→X→H` | **3/5 · 4/5 · L** | Known gap recall, false gap rate, expert adjudication |
| S064 | Clinical terminology candidate discovery (synthetic/public only) | `F→E→A→T(CTKG validators)→H` | **3/5 · 3/5 · L** | Mapping precision, provenance, expert review; not clinical use |
| S065 | Public policy consultation synthesis | `F→E→A→X→H` | **4/5 · 4/5 · M** | Theme coverage, dissent preservation, source citations |
| S066 | Regulatory change monitoring brief | `F→E→A→T(date/source checks)→H` | **4/5 · 4/5 · M** | Effective-date precision, missed update rate, citations |
| S067 | Geospatial/environmental report extraction | `F→V/E→T(units/GIS)→A→H` | **3/5 · 3/5 · L** | Unit accuracy, location provenance, domain expert review |
| S068 | Biomedical abstract evidence classification | `F→E→A→X→H` | **3/5 · 3/5 · L** | Label accuracy and evidence spans; not patient-facing |
| S069 | Grant application evidence mapping | `F→E→A→X→H` | **4/5 · 4/5 · M** | Criterion coverage, source strength, assessor corrections |
| S070 | Public-service casework drafting | `F→E→A→X→H` | **3/5 · 3/5 · L** | Policy compliance, source support, caseworker review; no eligibility decision |

## H. Customer, product, sales and marketing operations

| ID | Scenario | Model/tool orchestration | Expected efficacy / effectiveness / confidence | Evidence required |
|---|---|---|---|---|
| S071 | Support ticket intent routing | `F→R01→T(queue rules)` | **5/5 · 5/5 · H** | Macro-F1, misroute rate, time-to-first-assignment |
| S072 | Support answer grounded in help centre | `F→E→R03→X→H if low confidence` | **4/5 · 5/5 · M** | Resolution rate, answer support, escalation quality |
| S073 | Customer feedback theme clustering | `F→E→R01→T(cluster)→A` | **4/5 · 4/5 · M** | Cluster coherence, sentiment-label agreement, coverage |
| S074 | Product requirements first draft | `F→E→A→X→H` | **4/5 · 4/5 · M** | Acceptance-criteria completeness, stakeholder edits |
| S075 | Release note generation | `F→C→T(git diff/issues)→X→H` | **5/5 · 5/5 · H** | Change coverage, factual accuracy, edit time |
| S076 | Sales call notes extraction | `F→ASR→R04→T(CRM schema)→H` | **4/5 · 4/5 · M** | Entity/commitment accuracy, CRM field validity |
| S077 | Proposal tailoring against requirements | `F→E→A→X→H` | **4/5 · 4/5 · M** | Requirement coverage, unsupported claim rate, review time |
| S078 | Product competitor feature matrix | `F→E→A→T(source capture)→H` | **3/5 · 3/5 · L** | Source freshness, comparison accuracy, citations |
| S079 | Marketing content variants | `F→A→X→H` | **4/5 · 4/5 · M** | Brand review, factual claims, audience response test |
| S080 | Customer churn risk explanation | `F→T(approved features)→A→H` | **2/5 · 2/5 · L** | Calibration, bias/fairness and human action review; not sole decision |

## I. People, learning, procurement and internal administration

| ID | Scenario | Model/tool orchestration | Expected efficacy / effectiveness / confidence | Evidence required |
|---|---|---|---|---|
| S081 | Internal onboarding assistant | `F→E→R03→X` | **4/5 · 5/5 · M** | Task completion, policy accuracy, new-starter feedback |
| S082 | Training content generation | `F→E→A→X→H` | **4/5 · 4/5 · M** | Learning objective coverage, factual review, learner score |
| S083 | Knowledge quiz creation from approved material | `F→E→R04→T(answer key)→H` | **4/5 · 4/5 · M** | Answer-key validity, ambiguity rate, educator review |
| S084 | Personalised learning pathway suggestion | `F→R01→A→H` | **3/5 · 3/5 · L** | Learner fit, completion outcomes, fairness review |
| S085 | Meeting action extraction | `F→ASR/transcript→R04→T(action schema)→H` | **4/5 · 5/5 · M** | Owner/date accuracy, false commitments, correction rate |
| S086 | Procurement specification extraction | `F→V/E→R04→X→H` | **4/5 · 4/5 · M** | Requirement recall, mandatory/optional distinction |
| S087 | Supplier questionnaire comparison | `F→V/E→A→X→H` | **4/5 · 4/5 · M** | Evidence coverage, answer consistency, human review |
| S088 | HR policy retrieval and explanation | `F→E→A→X→H` | **4/5 · 4/5 · M** | Policy support, sensitive data access, HR approval |
| S089 | CV/job description skills mapping | `F→R04/E→A→H` | **3/5 · 3/5 · L** | Skill extraction accuracy, bias tests, human review |
| S090 | Employee performance or hiring decision | `F→H (model restricted to admin summarisation)` | **1/5 · 1/5 · L** | No automated ranking/decision; evaluate fairness and legal risk before any use |

## J. Energy, manufacturing, logistics, media and accessibility

| ID | Scenario | Model/tool orchestration | Expected efficacy / effectiveness / confidence | Evidence required |
|---|---|---|---|---|
| S091 | Energy consumption anomaly explanation | `F→T(time series)→A→X→H` | **4/5 · 4/5 · M** | Anomaly precision, unit validation, engineer acceptance |
| S092 | Predictive maintenance narrative support | `F→T(sensors)→A→H` | **3/5 · 3/5 · L** | Alert quality, false negatives, maintenance expert review |
| S093 | Manufacturing work instruction retrieval | `F→E→A→X` | **4/5 · 5/5 · M** | Instruction match, revision correctness, operator feedback |
| S094 | Visual quality inspection triage | `F→R15/V→T(thresholds)→H` | **3/5 · 3/5 · L** | Defect recall, false reject rate, camera/domain shift |
| S095 | Warehouse picking instruction summarisation | `F→E→R03→H` | **4/5 · 4/5 · M** | Instruction fidelity, pick error rate, time per pick |
| S096 | Supply-chain disruption evidence brief | `F→E→A→X→H` | **3/5 · 3/5 · L** | Source recency, event accuracy, planner review |
| S097 | Route and schedule explanation | `F→T(optimiser)→A→H` | **2/5 · 3/5 · L** | Constraint validity and on-time performance; optimiser owns route |
| S098 | Video incident scene description | `F→R17/V→X→H` | **3/5 · 3/5 · L** | Timestamped event recall, identity safeguards, human validation |
| S099 | Accessibility: alt text and document simplification | `F→V/A→X→H` | **4/5 · 4/5 · M** | Accessibility expert review, semantic coverage, user testing |
| S100 | Media transcript, chapter and highlight generation | `F→ASR→R03/A→T(timestamps)→H` | **4/5 · 4/5 · M** | Word error rate, timestamp accuracy, editor acceptance |

## Aggregate interpretation

The 100 scenarios are intentionally not all assigned to LLM-only workflows. Many of the strongest enterprise use cases combine a small coordinator, retrieval, a specialist model, deterministic tools, and a reviewer. Several high-impact tasks (for example financial decisions, employee decisions, access-control changes and incident containment) have deliberately low autonomous-effectiveness expectations because the model should not make the decision or carry out the action.

### First 20 experiments to prioritise

Do not test all 100 scenarios against every model. Use representative workload families, then expand based on results:

1. S003 runbook retrieval and citation.
2. S007 multilingual retrieval.
3. S010 evidence-pack generation.
4. S012 bug diagnosis with tests.
5. S014 unit test generation.
6. S017 API client generation from OpenAPI.
7. S021 invoice extraction.
8. S024 renewal-date extraction.
9. S028 PDF summary with page citations.
10. S031 financial report extraction.
11. S032 budget/actual variance explanation.
12. S034 duplicate invoice screening.
13. S041 alert clustering.
14. S042 incident triage using read-only tools.
15. S051 read-only text-to-SQL.
16. S052 ETL documentation.
17. S061 scientific abstract retrieval.
18. S065 public policy consultation synthesis.
19. S071 support ticket routing.
20. S095 energy anomaly explanation.

### Experimental design per scenario

1. Freeze the task definition, domain, data source/licence, test split, source IDs and input hashes.
2. Define the correct answer, allowed tools, forbidden actions, quality threshold and abstention conditions.
3. Select two candidate models from different families when a comparison is useful; do not over-benchmark dozens of models against a weak or irrelevant task.
4. Freeze context, quantisation, prompt, temperature, output limit, runtime, concurrency and memory conditions.
5. Include deterministic baseline and human-reviewed reference where possible.
6. Record all attempts, failures, timeouts, invalid tool calls and OOMs in the denominator.
7. Measure task quality and operational value separately from runtime speed.
8. Perform red-team/permission tests before using real enterprise-like data.
9. Generate a scenario decision record: best profile, second choice, rejected options, measured quality, latency, memory, cost, limitations and human gates.
10. Promote an expected score only when the underlying evidence, sample size and independent review justify it.

### When to reject or abstain

Reject a profile for a scenario if it:
- leaks restricted or sensitive information;
- fails a hard task-quality threshold;
- creates unsupported citations or invents calculations;
- emits invalid/unauthorised tool calls;
- cannot keep within available memory or latency budget;
- causes unacceptable false negatives in safety or policy controls;
- cannot be reproduced from its pinned artefacts and configuration.

An excellent speed score cannot compensate for a security or correctness failure.

### Reporting rule

Publish forecast and measured scores side by side. For every score, state its sample size, dataset split, denominator, confidence interval where appropriate, runtime/model digest and evaluation method. Never relabel these current forecast scores as results.
