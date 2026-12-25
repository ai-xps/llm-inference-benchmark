# M5 Max Enterprise Local AI Systems Playbook

**Programme:** AI-XPS Local AI Systems Lab  
**Host:** Apple MacBook Pro M5 Max, 128 GB unified memory  
**Parent workstream:** LLM Inference Benchmark — Cross-Platform  
**Status:** architecture and research plan; hardware deployment and production readiness are not yet verified  
**Date:** 25 December 2026

## Executive objective

Turn the M5 Max into a rigorously measured, local-first AI systems engineering environment that demonstrates how an organisation can run useful AI workloads close to its data, with controlled access, traceable evidence, predictable costs and human oversight.

The objective is not to maximise RAM consumption or claim that local models replace every hosted model. It is to discover which workloads benefit from local execution, which model/runtime/orchestration configuration is best for each workload, where external models remain better, and the measurable break-even point.

Five model profiles form the initial portfolio. They are candidates to test, not pre-certified winners. Keep the existing single-request benchmark intact; build serving, model routing and agent concurrency as separately measured capabilities.

## 1. The five model profiles

| Profile | Candidate | Runtime / format | Primary job | Why this profile earns a place |
|---|---|---|---|---|
| P1 — Coordinator | Qwen3-8B, MLX affine 4-bit; compare 8-bit | MLX-LM | Intent routing, sensitivity classification, extraction, schema-first routine work, short summaries | Small enough to keep warm; existing M5 Max measurements give a baseline. |
| P2 — Deep analyst | Qwen3-32B; 4-bit primary, BF16 control | MLX-LM | Complex reasoning, long-document synthesis, policy comparison, evidence review | Tests whether the larger reasoning model adds enough quality to justify its memory and latency cost. Existing research work pins source revision 9216db5781bf21249d130ec9da846c4624c16137. |
| P3 — Coding specialist | Qwen3-Coder-Next, MLX 4-bit candidate | MLX-LM | Repository understanding, code generation, test authoring, refactoring and review | 80B total / 3B activated parameters; the current MLX conversion is listed at about 44.8 GB. Active parameters describe computation, not the storage required for the full expert weights. |
| P4 — Visual document analyst | Qwen3-VL-8B-Instruct, MLX 4-bit candidate | MLX-VLM | Image, scan, screenshot, diagram and page-level extraction | Adds multimodal private document processing; separate vision runtime and evaluation path. |
| P5 — Retrieval specialist | Qwen3-Embedding-0.6B, MLX 8-bit candidate | MLX embeddings | Semantic retrieval, code/document search and local knowledge indexing | About 633 MB in the listed conversion; designed for embeddings, supports multilingual retrieval and long text. |

**Model preparation rule:** freeze the upstream source revision, converted model revision, artefact hashes, licence, conversion tool and configuration before downloading or benchmarking. Existing Qwen3-8B and Qwen3-32B pins must be preserved. Resolve and pin the Coder-Next, VL and embedding revisions at preparation time; never use a moving main branch as reproducible evidence. Re-check licences and architecture support.

**Model fit rule:** model size is not the same as request memory. Include weights, KV cache, temporary allocations, vision image patches, runtime overhead, simultaneous requests and macOS. Keep at least 15–20 GiB practical headroom unless a controlled boundary experiment says otherwise. Qwen3-Coder-Next's 3B active parameters do not make its full 80B expert weights a 3B memory footprint. Begin with 8K/16K/32K coding contexts and increase only after measured fit and stability. The 256K native context advertised for a model is not a guarantee that 256K fits at useful concurrency on this Mac.

**Residency rule:** prefer a warm small coordinator and embedding model only if measured memory pressure permits. Treat the 32B analyst, 80B Coder-Next and VL worker as specialist slots with explicit load/unload policies. Start with one heavy specialist active at a time. Introduce bounded fan-out only after per-model memory and queue measurements show a safe envelope. Never force memory pressure or fill RAM with dummy allocations.

## 2. Five enterprise orchestration patterns

### Use case A — Private knowledge, policy and research assistant

**Business problem:** staff need answers across internal policies, technical manuals, research, project decisions and approved records without sending source documents to external inference services.

**Flow:** request policy gate → P1 intent/sensitivity router → P5 hybrid retrieval (dense + lexical + metadata filters) → ACL check before text reaches a model → P1 extractive answer for simple questions or P2 synthesis for complex questions → independent evidence/claim check → cited response or abstention → human correction captured as an evaluation label.

**Value to measure:** retrieval Recall@k / MRR, citation validity, supported-claim rate, abstention quality, task completion time, repeat queries, and external token calls avoided. Use EvidenceOps and Claim Support Lab for evidence and claim evaluation; HIP and CTKG are domain adapters, not a reason to hard-code the whole local platform to healthcare.

**Boundary:** a retrieved document is untrusted input. A citation must resolve to the actual source span. Permission filtering occurs before generation. Never infer authorisation from model judgement.

### Use case B — Software engineering and secure code review

**Business problem:** organisations want codebase-aware assistance while keeping proprietary source, secrets and architecture local.

**Flow:** repository allow-list and clean worktree → P1 request router → P3 code specialist → read-only repository tools and dependency metadata → isolated test/lint/type-check/SAST execution → P1 or P2 independent review of the diff and test evidence → developer approval → optional branch/PR creation. The model proposes; deterministic tools establish whether code runs and tests pass.

**Value to measure:** accepted suggestion rate, tests passed, escaped defects, vulnerabilities introduced/fixed, review time, issue-to-PR lead time, model load churn, and hosted coding-token spend avoided.

**Boundary:** never allow a model to push to main, change branch protection, rotate credentials, deploy, or execute arbitrary host shell commands without an explicit human approval. No secrets in prompts, logs or traces.

### Use case C — Private document and visual operations

**Business problem:** contracts, forms, tables, screenshots, scanned PDFs and diagrams arrive in formats that conventional text-only pipelines cannot reliably interpret.

**Flow:** local file intake and malware/type checks → P4 visual extraction → strict JSON schema and page/region references → deterministic validation and arithmetic → P5 indexing where useful → P2 synthesis only for multi-document analysis → review of low-confidence or high-impact fields.

**Value to measure:** field-level precision/recall/F1, exact numeric extraction, page/region provenance, exception rate, human correction time, throughput per page, and third-party OCR/VLM spend avoided.

**Boundary:** the VLM is not a signature verifier, legal reviewer or decision authority. Preserve original documents and hashes; never silently overwrite them with generated text.

### Use case D — Finance, operations and management intelligence

**Business problem:** analysts need reconciled figures, variance explanations and source-backed summaries across reports, tables and controlled datasets.

**Flow:** P1 classifies the task → P5 retrieves approved records → deterministic SQL/Python performs calculations → P2 explains the result with provenance → a separate verifier recomputes key numbers and validates units/time periods → analyst signs off.

**Value to measure:** numeric exact match under predeclared tolerances, calculation-trace validity, source coverage, report preparation time, rework rate, and avoided hosted inference spend.

**Boundary:** calculations must be executed by deterministic code, not invented in prose. The system does not make investment, credit, accounting or regulated financial decisions.

### Use case E — IT operations and security triage copilot

**Business problem:** teams need to classify alerts, search runbooks, correlate operational evidence and propose safe next actions without granting a language model unrestricted infrastructure control.

**Flow:** telemetry intake with secret/PII redaction → P1 severity and task classification → P5 retrieval over approved runbooks and service metadata → P2 diagnostic synthesis or P3 script explanation → deterministic read-only diagnostics → critic/checklist → operator approval for any state-changing action.

**Value to measure:** mean time to acknowledge/triage, correct severity, false-positive and false-negative rates, runbook citation quality, time to produce a safe remediation plan, and avoided hosted tokens.

**Boundary:** read-only by default. A model must never independently isolate hosts, alter firewall rules, delete data, rotate credentials, change IAM, or deploy code. Every write action requires a typed tool contract, least-privilege identity, explicit approval, idempotency and audit evidence.

## 3. Shared orchestration architecture

Separate the local inference control plane from the benchmark runner.

1. **Policy gateway:** authenticate the caller, apply project/tenant permissions, classify data sensitivity, set network policy and enforce request budgets.
2. **Model router:** choose among P1–P5 from task type, sensitivity, quality requirement, context size, latency SLO and measured memory envelope. A deterministic policy table must be the fallback; do not let an LLM decide its own privileges.
3. **Model registry:** record source/revision, conversion revision, hashes, licence, context limit, quantisation, runtime compatibility, test results, memory envelope and approved use cases.
4. **Residency manager:** pin/unpin models, reserve memory, evict only when safe, detect failed loads, queue work and prevent overload. Model swap and KV-cache behaviour must be measured.
5. **Workflow orchestrator:** bounded state machine with named roles, typed tools, retry ceilings, deadlines, cancellation, idempotency, durable state and human interrupts. Use sequential or fan-out/fan-in only where the result justifies the extra resource cost.
6. **Retrieval plane:** lexical + dense retrieval, source provenance, metadata and ACL filtering, immutable source hashes, versioned indexes and evidence spans.
7. **Deterministic tools:** SQL, Python, schema validation, unit tests, lint/type checks, SAST, package scanning and arithmetic. LLMs explain these results; they do not substitute for them.
8. **Verification plane:** model output checks, claim/source support, schema validation, policy checks and agent trajectory evaluation. Escalate, abstain or request review when thresholds are not met.
9. **Human approval:** required before external side effects, sensitive decisions, code merge, infrastructure writes, public communication or production deployment.
10. **Observability:** traces, metrics and structured events for model selection, token counts, latency, queues, errors, memory, tool calls and approvals. Capture metadata by default; prompt, document and output content must be opt-in, redacted, access-controlled and retention-limited.
11. **Learning loop:** observe → identify a recurring pain or expensive path → formulate a hypothesis → create a frozen benchmark/workload → compare candidate models/configurations → evaluate quality, safety, cost and performance → recommend a change → human approval → release and re-measure. Never self-train on production data or self-deploy from inferred feedback.

Use the design patterns from [LangGraph](https://github.com/langchain-ai/langgraph) for durable stateful workflows and human interrupts; [LiteLLM](https://github.com/BerriAI/litellm) for a unified gateway, keys, spend tracking and policy integration; [OpenTelemetry GenAI Semantic Conventions](https://github.com/open-telemetry/semantic-conventions-genai) for standard spans/metrics/events; and [Promptfoo](https://github.com/promptfoo/promptfoo) for systematic evaluation and red-team tests. These are references to evaluate, not a mandate to install every dependency.

For Apple serving, compare the current MLX-LM path with [oMLX](https://github.com/jundot/omlx) (continuous batching, tiered KV cache, model lifecycle) and [MLX-Serve](https://github.com/ddalcu/mlx-serve) (local OpenAI/Anthropic/Ollama-compatible serving). Select one serving path by measured correctness, stability, observability, maintenance and footprint. Do not introduce two competing servers by default.

For retrieval, compare the current HIP BM25 + vector approach with [Qdrant](https://github.com/qdrant/qdrant) where metadata filtering, persistence or scale justifies a separate service. Do not add Qdrant merely for architectural decoration; retain a simpler embedded store where it meets the measured requirement.

## 4. Local security and infrastructure posture

- Start loopback-only; bind to 127.0.0.1. No LAN, VPN, tunnel or public exposure by default.
- If team access is later approved, require authenticated identities, TLS, network segmentation, rate limits, per-project quotas and least-privilege access.
- Keep FileVault enabled; use OS keychain or approved secret storage. Never commit credentials, private prompts, access tokens, private corpora or downloaded model weights.
- Maintain per-project storage boundaries, permission-aware retrieval, source provenance and deletion/retention controls.
- Deny outbound network by default for sensitive workloads; define explicit egress allow-lists for model downloads, updates and approved tools. A local model does not guarantee that telemetry or tools remain local.
- Execute generated code in disposable, resource-limited sandboxes with no host secrets and no default network access.
- Tools are allow-listed, typed and scoped. Read-only first; destructive or state-changing operations require human approval.
- Protect against prompt injection in retrieved files, malicious PDFs, poisoned repositories, tool output spoofing, model exfiltration and over-broad MCP permissions.
- Log actor, project, policy decision, model/revision, tool names, approval outcome, source IDs and hashes. Do not log raw sensitive prompts or documents by default.
- Run dependency/SBOM, secret, licence and vulnerability checks. Pin dependencies and model artefacts; verify hashes.
- Define backup, recovery, data retention and deletion before shared deployment.
- Use synthetic or explicitly licensed data in public demonstrations. Never use patient-identifiable, confidential employer, client or third-party data.

## 5. Measurement and decision scorecard

Every candidate configuration needs the same frozen workload and an immutable result record.

**Systems:** model load time, TTFT, prefill and decode (with precise metric provenance), end-to-end latency, tokens/s, queue wait, concurrency, throughput, peak process RSS, MLX allocator and system memory, memory pressure, model swap cost, failure/OOM rate, thermal drift and energy per task when actually measured.

**Quality:** exact/numeric accuracy, extraction F1, evidence-span support, citation correctness, retrieval Recall@k/MRR, schema validity, abstention and escalation quality, tool success and human acceptance. Do not blend task metrics across domains.

**Security:** policy bypass attempts, prompt-injection success, unauthorised tool attempts, secret exposure, permission-filter failures, unsafe output rate and audit completeness.

**Economics:** input/output/cached tokens, external provider prices and price timestamp, avoided requests, local electricity, local operating/support time, storage, depreciation/amortisation and fallback API use.

**Comparison labels:** same-backend direct repeat; controlled cross-runtime (same checkpoint/tokeniser/prompt/dtype/workload where possible); native-quantisation indicative (formats differ); or ineligible. Never rank incomparable tests as if they were equivalent.

Use at least 100 measured observations before making a strong p95 claim. Preserve failures, timeouts and OOMs in denominators. Separate task quality from runtime performance.

## 6. Commercial value and cost accounting

No monetary savings are asserted until measured data and a dated provider price snapshot exist.

For a given workload and month:

- Baseline cloud cost = input tokens × input price + output tokens × output price + cached-token charges + embedding/reranker charges + tool/API charges + any relevant egress or platform fees.
- Local variable cost = measured electricity kWh × actual tariff + incremental storage/consumables + attributable support/operations time + any approved fallback API use.
- Fully loaded local cost = local variable cost + monthly hardware depreciation/amortisation + software/maintenance allocation.
- Net saving = baseline cloud cost − fully loaded local cost.
- Effective saving rate = net saving ÷ baseline cloud cost.
- Human value = verified hours saved × loaded hourly labour cost, less review/rework introduced.
- Break-even volume = fixed local monthly cost ÷ (equivalent cloud unit cost − local variable unit cost), provided the denominator is positive.

Report two views: **marginal local economics** (the Mac is already owned; useful for this individual lab) and **fully loaded enterprise economics** (amortise hardware, support, storage, security and operations). Do not present sunk-cost economics as a universal business case. Security/data-residency benefit is a risk/control outcome; only convert it into money with an independently defensible risk or compliance calculation.

For each use case publish an executive one-pager with baseline, local profile, monthly volume, quality gate, latency SLO, cost inputs, measured local cost, avoided external spend, labour effect, break-even, sensitivity range, and what remains external. Refresh external prices from official vendor price pages at evaluation time and store the URL, currency, effective date and capture time.

## 7. Portfolio integration — keep project boundaries intact

| AI-XPS repository | Responsibility in this programme | Required integration |
|---|---|---|
| [llm-inference-benchmark](https://github.com/ai-xps/llm-inference-benchmark) | Hardware, runtime, model-format, memory and serving evidence | Five profile candidates, capacity matrix, multi-model residency benchmark, cost/energy measurements. |
| [evidenceops](https://github.com/ai-xps/evidenceops) | Governed workflow orchestration, evidence trace and human review | Use local model gateway through an adapter; preserve approval gates, audit trail and existing HTTP boundaries. |
| [agent-reliability-benchmark](https://github.com/ai-xps/agent-reliability-benchmark) | Independent agent tool-use and workflow reliability | Replay identical task suites against profiles; measure success, tool validity, recovery and safety separately from speed. |
| [healthcare-intel-platform](https://github.com/ai-xps/healthcare-intel-platform) | Retrieval service and cited answers over approved synthetic/public sources | Evaluate local embedding/reranking/answer writers behind existing interfaces; retain source citations, ACL and abstention. |
| [clinical-term-kg](https://github.com/ai-xps/clinical-term-kg) | Terminology/ontology authority and validation | Keep graph meaning and validation independent of the model; model proposes, deterministic validation governs. |
| [claim-support-lab](https://github.com/ai-xps/claim-support-lab) | Claim-to-evidence evaluation | Evaluate grounded claims and human agreement; never substitute LLM judge scores for human labels. |
| [model-adaptation-lab](https://github.com/ai-xps/model-adaptation-lab) and [finetune-model-lab](https://github.com/ai-xps/finetune-model-lab) | Controlled adaptation and fine-tuning | Fine-tune only where a frozen base-model evaluation exposes a real gap; preserve splits and compare against the frozen base. |
| [predictivemodelling-mlops](https://github.com/ai-xps/predictivemodelling-mlops) | Deferred ML lifecycle work | Reuse later for model registry/deployment/monitoring patterns only when reprioritised; do not silently activate the deferred project. |
| [ai-engineering-bridge](https://github.com/ai-xps/ai-engineering-bridge) | Portfolio map and shared engineering standards | Maintain the cross-repository dependency map, local-AI architecture pointer and verified claim boundaries. |

Projects remain independently installable, testable and reviewable. Prefer versioned APIs and thin adapters to direct package imports. No broad monorepo consolidation.

## 8. Autonomous opportunity discovery and deployment loop

The lab should autonomously propose opportunities, not autonomously grant itself authority.

1. Observe approved, redacted workload metadata, error categories, user feedback, queue delays, model-load churn and cost records.
2. Cluster recurring task types and failure modes. Identify where a smaller model, retrieval, deterministic code, caching, batching or a specialist model might improve the outcome.
3. Produce an opportunity record: problem, affected project, baseline, evidence, candidate model/config, expected outcome, risks and cost hypothesis.
4. Create a reproducible experiment with a frozen dataset/split, configuration hash and success criteria.
5. Run safe local tests, including red-team and regression suites. No automatic downloads until explicitly approved.
6. Compare quality, latency, memory, reliability, security and cost. If quality or security falls below threshold, reject the candidate even if it is faster or cheaper.
7. Generate a recommendation with confidence, evidence links, uncertainty and rollback plan.
8. Require human approval for model promotion, fine-tuning, cross-project integration, GitHub merge, network exposure or deployment.
9. After approval, produce a release branch/PR, CI evidence, updated project documentation and a Notion checkpoint.
10. Re-measure after each change. Keep the previous known-good profile available for rollback.

## 9. Delivery phases and acceptance gates

**Phase 0 — audit:** inspect local branch, PR, baseline evidence, dependencies, M5 Max environment, current model artefacts and free disk. No downloads or destructive changes.

**Phase 1 — profile matrix:** create version-pinned manifests and small deterministic synthetic workload fixtures for all five roles. Run the existing Qwen3-8B baseline unchanged; add one profile at a time.

**Phase 2 — specialist proof:** Qwen3-32B 4-bit, Coder-Next 4-bit, VL 4-bit and embedding 8-bit smoke runs. Capture memory, runtime versions and output hashes. A profile is blocked if its runtime/architecture is not supported; do not substitute a mock and call it success.

**Phase 3 — model serving and residency:** compare MLX-LM, oMLX and MLX-Serve on the same supported model/workload; measure cold load, warm latency, unload/reload, KV cache, concurrency, memory pressure and crash recovery. Select one.

**Phase 4 — real orchestrations:** implement five task flows with trace IDs, bounded queues, timeouts, typed tool contracts and human review. Test sequential first, then bounded concurrency. Keep agent quality in Agent Reliability Benchmark / EvidenceOps.

**Phase 5 — enterprise hardening:** policy gateway, access control, sandboxing, secret hygiene, egress policy, telemetry minimisation, red-team tests, recovery and backup procedures.

**Phase 6 — economics and portfolio evidence:** publish cost calculator inputs and dated price snapshots; demonstrate one end-to-end workload from each business use case; update project pages, repository docs and the portfolio capability map.

**Phase 7 — controlled deployment:** only after local gates pass, choose one service for deployment. Cloud provisioning, paid APIs, domain exposure, credentials, production writes or hardware purchases require explicit user approval.

Done means reproducible, not merely implemented: tests pass; model revisions and hashes are frozen; one successful run and its failures are recorded for each claimed profile; orchestrations have measurable task and systems outcomes; cost assumptions are auditable; security gates are tested; docs and Notion match GitHub; and limitations are explicit.

## 10. Open-source implementation references

- [oMLX](https://github.com/jundot/omlx) — Apple Silicon inference serving, continuous batching, hot/cold KV-cache ideas and model lifecycle.
- [MLX-Serve](https://github.com/ddalcu/mlx-serve) — local serving/API compatibility and client integrations.
- [LangGraph](https://github.com/langchain-ai/langgraph) — stateful orchestration, durable execution and human-in-the-loop control.
- [LiteLLM](https://github.com/BerriAI/litellm) — gateway patterns, unified API, spend control, keys and guardrails.
- [OpenTelemetry GenAI Semantic Conventions](https://github.com/open-telemetry/semantic-conventions-genai) — trace/metric/event vocabulary and sensitive-content capture guidance.
- [Promptfoo](https://github.com/promptfoo/promptfoo) — model evaluation and red-teaming workflows.
- [Qdrant](https://github.com/qdrant/qdrant) — persistent vector retrieval and metadata filtering where scale warrants a separate service.

Treat all external projects as design references. Re-check their current releases, maintenance, licence, dependencies, security posture and Apple Silicon compatibility before adopting them. Reuse patterns, not code copied without licence review.

## 11. Explicit non-goals

- Artificially filling the Mac's memory or running multi-day soak tests without an evidence-backed question and operator oversight.
- Claiming a model's native maximum context as tested or useful on this host.
- Calling parallel model requests an agent system without real orchestration, tool contracts, bounded state and traces.
- Treating 3B active parameters as the full memory requirement of an 80B MoE model.
- Treating local execution as automatically private, secure, cheap, legally compliant or production-ready.
- Claiming monetary savings before recording the workload, baseline price, local TCO and quality parity.
- Auto-merging code, provisioning infrastructure, publishing sensitive data, or making clinical/legal/financial/production decisions.
