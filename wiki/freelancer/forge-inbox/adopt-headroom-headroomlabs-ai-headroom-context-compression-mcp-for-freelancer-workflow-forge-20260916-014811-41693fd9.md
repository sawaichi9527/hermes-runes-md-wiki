---
title: Adopt headroom (headroomlabs-ai/headroom) context-compression MCP for freelancer workflow
project: freelancer
status: draft
source: forge.create-flat
operation_id: forge-20260916-014811-41693fd9
proposal_type: agent_memory
proposed_by: runes-holder
provenance: agent_cli
confidence: 0.5
trust_class: unverified
---

# Adopt headroom (headroomlabs-ai/headroom) context-compression MCP for freelancer workflow

# Selection decision (选型决策)

Adopt **headroom** (`headroomlabs-ai/headroom`, Apache 2.0, ~72.3k stars / 5.5k forks) as a **partial adoption** into the freelancer workflow: **MCP-server mode + proxy** as the local context-compression tier, positioned *downstream* of the existing code-knowledge-graph selections (`code-review-graph`, `codebase-memory-mcp`). Do NOT replace them — they answer a different question.

headroom is a local-first, MCP-native, reversible (CCR = Compress-Cache-Retrieve) agent context-compression layer that runs before tool outputs / logs / RAG chunks / files / conversation history reach the LLM. It exposes exactly three MCP tools (`headroom_compress`, `headroom_retrieve`, `headroom_stats`); host-agnostic, lists Hermes Agent among supported hosts, needs no own API key, and data never leaves the machine. Recommended carrier: **MCP-server + proxy** (proxy auto-compresses all traffic; MCP tools give on-demand compression/retrieval; `headroom_stats` aggregates sub-agent totals).

## Complementarity with existing selections (与既有选型的互补定位)

- **code-review-graph** (tirth8205, ~31.5k stars, MIT): selection/pagination tier — decides *what* code to surface (Tree-sitter static parse, deterministic, zero-token build). → headroom: compression tier — shrinks *how much of what is sent* reaches the model. They compose as a "selection → compression" chain; different data layers, non-conflicting tool names.
- **codebase-memory-mcp** (DeusData, ~43.4k stars, MIT): indexes codebases into a persistent knowledge graph ("where is X / what depends on Y"). → headroom compresses the payload reaching the LLM. Complementary, not duplicative.

## Evidence summary (soft-verified by researcher t_fb508c53 — final judgment is the USER's)

- **Model:** kompress-v2-base (ModernBERT-base 149M + LoRA 3.4M trainable). Extractive compressor predicting keep/drop per token; hard-keep overlay enforces names/dates/numbers/URLs/code identifiers via GLiNER + regex. Eval metrics (test split, threshold=0.5): F1 **0.918**, must_keep_recall **0.974**, keep_rate 0.815 (18% compression). Threshold tuning trades aggressiveness for must-keep recall (conservative 0.30 → aggressive 0.70 drops must-keep to 0.908).
- **Token reduction:** self-reported only, no independent benchmark reproduced. Seeded offline proof table: code search 21%, SRE debugging 57%, codebase exploration 42%, GitHub triage 30%. Marketing headline "20% fewer for coding, 60–95% for JSON" is best-case; repo itself says savings scale with payload repetitiveness and prose compresses little. → headline figure is best-case, not typical.
- **Accuracy evals** (N=100 each): GSM8K 0.870→0.870 (±0.000), TruthfulQA 0.530→0.560 (within CI, not significant). Small + self-reported; treat "same answers" as a claim, not a guarantee.
- **Footprint:** compression latency <1ms (0.21ms p50 on 10K-token JSON, 1.4ms at 100K). Runs on ONNX Runtime (CPU-first, lightweight) or PyTorch (heavier, CUDA/MPS). Model ~600MB safetensors; LoRA adapter ~30MB. **No published RAM/CPU footprint number — open question.**
- **Reversibility:** CCR originals cached locally, retrieved on demand by hash → safety valve against over-compression. TTL caveat: MCP originals expire after 1h, proxy content after 30min (`HEADROOM_CCR_TTL_SECONDS`). Marathon sessions may lose retrieval availability.

## Open questions / risks (未决问题与风险)

- No published RAM/CPU footprint number; `[ml]`/PyTorch path heavier than ONNX/sandbox path.
- 1h/30m CCR TTL limits marathon freelancer runs — real failure mode for long sessions.
- MCP-on-demand overhead can inflate `/usage` in Claude Code (tool-call context counts into session); prefer proxy path for steady-state traffic.
- Model binds to own `kompress-v2-base` (HF) + ONNX Runtime; quality may drift as model changes. Apache 2.0 = no lock-in.
- Accuracy evals are small (N=100) and self-reported; "v2 vs v1" has no apples-to-apples external benchmark — only the "v2" designation and domain-specific training data are differentiators.
- PATH/CLI gotcha: `"command": "headroom"` in MCP config requires the executable on host PATH at startup; project-venv install breaks it (use `uv tool install`/`pipx` global or absolute path).

## When NOT to adopt

Single-provider native compaction only, short-conversation/prose-heavy workload, or a sandbox that cannot run a local process → limited savings, keep status quo.

## Evidence URLs (soft-verified by researcher — do not re-verify)

- GitHub README: https://github.com/headroomlabs-ai/headroom
- MCP tools docs: https://docs.headroomlabs.ai/docs/mcp
- Installation: https://docs.headroomlabs.ai/docs/installation
- Kompress-v2-base model card: https://huggingface.co/chopratejas/kompress-v2-base
- Configuration (ONNX/PyTorch): https://headroomlabs-ai.github.io/headroom/configuration/
- code-review-graph README: https://github.com/tirth8205/code-review-graph
- codebase-memory-mcp README: https://github.com/DeusData/codebase-memory-mcp
