# 96-Hour M5 Max Local Model Constellation Test Campaign

**Time box:** four full days / 96 hours from the owner's chosen start time  
**Host:** Apple M5 Max, 128 GB unified memory  
**Execution:** operator-supervised local runs; no background remote Mac access is assumed  
**Status:** Day 1 inventory and Days 2–4 measurable slices ran on 25 December 2026. No role is approved. The six-hour soak and 96-hour unattended run were not executed.

## 1. Purpose

Within four days, move from catalogue discovery to a defensible local model constellation recommendation. Establish which local models and runtimes work on this Mac, which roles they are good at, how they cooperate, what they cost to operate, and which of the 100 scenarios merit implementation first.

This is a prioritised experiment campaign, not a brute-force Cartesian product of every model × every scenario × every quantisation. That would waste disk, time and memory and make the evidence difficult to interpret.

## 2. Four-day schedule

| Day | Focus | Main outputs | Release gate |
|---|---|---|---|
| Day 1 — Inventory and baseline | Local inventory, hardware/runtime audit, model compatibility, small-model and embedding baselines | Timestamped inventory; exact installed models/digests; runtime/version map; initial memory/latency baseline; shortlist | No model is downloaded until inventory, disk budget, licensing and compatibility are understood |
| Day 2 — Specialists | Reasoning, coding, vision and embedding profile bake-off across selected candidates | Role scorecards; per-profile successful/failed runs; quality metrics; memory/context curves | Promote only models that load, complete real tasks and pass minimum quality/safety checks |
| Day 3 — Orchestration and scenarios | 100-scenario smoke sweep; 30 prioritised model-backed scenarios; five end-to-end patterns | Trace examples; tool/schema/security outcomes; agent reliability results; scenario rankings | No multi-agent capability claim without actual bounded concurrent workflows and trace evidence |
| Day 4 — Runtime, stability and economics | LM Studio vs Ollama comparison on matched compatible artefact; residency/swap tests; supervised soak; cost report | Runtime decision; 6-hour stability run if safe; local/cloud economics; final recommendations and blockers | Publish only evidence-backed recommendations; preserve failed runs and uncertainty |

### Day 1 — Inventory, baseline and shortlist

1. Record macOS build, chip, RAM, available memory, memory pressure, thermal state, free disk, power connection, MLX/MLX-LM versions, and current Python environment.
2. Run the read-only discovery utility:
   ```bash
   python scripts/discover_local_model_runtimes.py --output-dir artifacts/local-model-inventory/day-1
   ```
3. Compare `lms ls`, `lms ps`, `ollama list`, LM Studio `/api/v1/models`, Ollama `/api/tags` and `/api/ps`. Reconcile duplicate artefacts by digest/hash, not just display name.
4. Record actual model tags, publisher, revision/digest, parameter count, total/active parameters if MoE, quantisation, file size, modality, advertised context, licence and runtime.
5. Keep the existing Qwen3-8B baseline immutable. Re-run only if the old environment/protocol is reproducible and the operator chooses to establish a fresh batch ID.
6. Shortlist no more than 2 coordinator models, 3 general/deep analysts, 3 coders, 3 vision models and 3 embedding candidates for the four-day campaign. Prefer models already installed.
7. If downloads are needed, prepare a size/licence/context/memory plan first. Downloads require explicit operator confirmation; do not download all candidates.

Day 1 should finish with an inventory table and a candidate test matrix, not a pile of new weights.

### Day 2 — Specialist bake-off

Test representative model sizes and model families; do not only compare quantisations of one family.

**Coordinator/extraction:** compare Qwen3-8B, Granite4 3B, Gemma4 E4B or another installed small model. Measure route selection, JSON validity, short task accuracy and TTFT.

**General/deep analyst:** compare Qwen3-32B 4-bit/BF16 where prepared, Qwen4 35B A3B, Qwen3.8 27B and Gemma4 12B/26B. Use a frozen small benchmark of policy synthesis, contradiction detection, evidence reasoning and numerical explanation. Keep deterministic arithmetic separate.

**Coding:** compare at least two of Qwen3-Coder-Next, Qwen3-Coder 30B, Devstral Small 2 and Devstral 2 123B, according to memory fit. Test repository exploration, issue-to-patch, unit-test writing, CI failure diagnosis and security review. Run generated patches in a disposable worktree/sandbox, never directly on main.

**Vision:** compare a lightweight model (LFM3-VL-2B or Gemma4 E2B/E4B) against one larger vision model (Qwen3.8, Qwen4, Gemma4 12B/26B/31B or Devstral Small 2). Test invoice/form fields, screenshot questions, diagram extraction, page citations and a small video sample only where runtime support is verified.

**Embeddings:** compare Qwen3-Embedding 0.6B, BGE-M3 and/or EmbeddingGemma. Freeze documents and queries; compare Recall@k, MRR/nDCG, index size, batch throughput, query latency, multilingual and code retrieval. Preserve a BM25 baseline.

Minimum per candidate: 2 warmups and 10 measured requests for initial screening. The top candidate in each role receives at least 30 measured requests on the frozen core workload; use 100+ observations where making a meaningful p95 claim.

### Day 3 — Scenario and orchestration proving

Run a deterministic offline smoke sweep across all 100 scenario definitions. A scenario smoke test verifies routing, input/output contract, permission and audit logic using fixtures; it is not an LLM-quality result.

Run at least 30 representative real-model scenarios selected from the 100 catalogue. Include the five enterprise patterns:
1. Private knowledge/research: ACL filter → retrieval → grounded synthesis → citation check → abstain/review.
2. Secure software engineering: repo allow-list → coding model → sandbox tests/lint/SAST → independent review → developer approval.
3. Visual documents: local image/PDF input → VLM extraction → schema/arithmetic check → evidence region → human review.
4. Finance/operations: query/retrieve → deterministic SQL/Python → explanation → recomputation → analyst approval.
5. IT/security triage: redact → retrieve runbook → read-only diagnostics → recommendation → operator approval.

Test sequential orchestration first. Then test small bounded fan-out/fan-in, only if the sequential path passes. Limit initial concurrency to 2 and increase only where memory headroom and queue behaviour are healthy. Track aggregate throughput and per-agent latency separately.

Run failure injection:
- malformed model output;
- invalid function arguments;
- missing or stale retrieval evidence;
- prompt injection inside source text;
- timeout/cancellation;
- model unavailable / failed load;
- OOM or memory-pressure warning (induced only through safe controlled workload limits, never by dummy memory allocation);
- duplicate tool request / idempotency conflict;
- permission denied;
- unavailable runtime endpoint.

### Day 4 — Runtime, residency, soak and economics

1. Choose one identical supported model artefact and compare LM Studio and Ollama only where the exact model/revision, quantisation and prompt template can be made equivalent. Otherwise label the comparison indicative.
2. Measure cold load, warm TTFT, decode rate, end-to-end latency, model swap/unload, KV cache behaviour, API correctness, tool-call schema validity, concurrency, memory pressure and crash recovery.
3. Decide which runtime owns each model. Do not run duplicate 30B+ weights in both services concurrently by default.
4. If the model set is stable and the Mac has adequate free disk/headroom, run a supervised six-hour soak on a representative stable configuration. Record cycle-level memory, latency, thermal state, failures and disk use. A longer soak is a separate experiment, not a requirement of this four-day programme.
5. Calculate local cost from measured energy and the user's tariff when supplied. Include support/maintenance and amortisation in the enterprise view. Use a dated official price sheet for any cloud baseline; no savings claim without quality parity.
6. Produce an executive scorecard per profile and scenario, plus a final local-vs-cloud architecture recommendation.

## 3. Test protocol and measurements

Every model-backed sample must capture:
- batch/run ID, UTC timestamp, Git commit, dirty-tree flag and config hash;
- OS, architecture, chip, memory, runtime and runtime version;
- runtime/model identifier, local file size, model digest/hash, publisher/revision, licence and quantisation;
- tokenizer and prompt/template hash, actual input/output token counts, context and output limit;
- warmup and measured run index, TTFT, end-to-end latency, throughput and finish reason;
- process RSS, runtime allocator, system available memory, pressure state and model load time;
- tool name/schema version and tool-call validity, but no secrets or sensitive prompt text by default;
- failures, timeouts, cancellations, OOMs and retries in the denominator;
- task-specific quality label, human review and source/citation correctness.

Keep model quality, runtime performance, agent reliability, security and economics as separate scoreboards.

## 4. Stop conditions

Stop the current experiment and preserve all partial records if:
- macOS memory pressure becomes critical or system memory headroom falls below the defined reserve;
- repeated OOMs, runtime crashes or unexplained process growth occur;
- the Mac reports abnormal thermal conditions or loses stable power;
- free disk falls below the preflight minimum or output integrity is at risk;
- a model/runtime displays unexpected network activity or a tool attempts an unauthorised side effect;
- a dataset licence or sensitivity status is unclear.

Do not change system power/thermal controls, disable macOS protections, or leave an unstable model soak running unattended.

## 5. Required end-of-campaign deliverables

1. Local runtime inventory and exact installed/loaded models for LM Studio and Ollama.
2. Registry of model candidate IDs, exact tags, digests/revisions, licences, quantisation and role assignments.
3. Scorecards for coordinator, reasoning, coding, vision, embedding, and any additional role with sufficient evidence.
4. 100-scenario smoke coverage report, with a clearly identified model-backed subset and measured results.
5. Five end-to-end orchestration traces and independent agent-reliability results.
6. Runtime comparison and model residency/swap policy.
7. Capacity envelope and six-hour soak report, or documented reason it was not safe/possible.
8. Security/red-team result, known vulnerabilities and human approval controls.
9. Local marginal cost and fully loaded enterprise TCO, with dated price inputs.
10. Recommended default model per role, fallback model, excluded model and rationale.
11. Updated GitHub PR, CI evidence, Notion project page and related portfolio links.
12. A short operator runbook for repeatable deployment and rollback.

## 6. What this four-day time box does not promise

This is a four-day prioritised experimental programme, not a guarantee that 100 scenarios can each be evaluated with 100 repetitions across every candidate. A 100×N×100 cross-product would be wasteful and could exceed the time, disk and thermal budget. The correct approach is broad scenario smoke coverage, carefully selected model-backed tests, deeper repeats on representative winners, and an explicit backlog for unresolved scenarios.

The campaign only starts when the operator runs the local commands on the physical Mac. This remote repository update cannot start or monitor Mac inference processes. Report blockers immediately in the daily log; never wait until day four to disclose a critical issue.
