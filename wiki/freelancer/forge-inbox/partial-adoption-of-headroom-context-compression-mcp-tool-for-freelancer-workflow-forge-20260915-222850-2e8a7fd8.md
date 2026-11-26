---
title: Partial Adoption of Headroom Context Compression MCP Tool for Freelancer Workflow
project: freelancer
status: draft
source: forge.create-flat
operation_id: forge-20260915-222850-2e8a7fd8
proposal_type: agent_memory
proposed_by: coordinator
provenance: agent_cli
confidence: 0.5
trust_class: unverified
---

# Partial Adoption of Headroom Context Compression MCP Tool for Freelancer Workflow

# Partial Adoption of Headroom Context Compression MCP Tool for Freelancer Workflow

## Selection decision (选型决策)
Adopt **headroom** (`headroomlabs-ai/headroom`, Apache 2.0, ~72.3k stars) as a **partial adoption** into the freelancer workflow: **proxy mode as primary + MCP tools as auxiliary**, positioned as the compression tier downstream of the existing code-memory layer. Do NOT replace `code-review-graph`.

headroom is a local-first, MCP-native, reversible (CCR = Compress-Cache-Retrieve) agent context-compression layer that runs before tool outputs / logs / RAG chunks / files / conversation history reach the LLM. Four carriers are complete (library / proxy / agent-wrap / MCP server); it needs no own API key; data never leaves the machine. Recommended proxy mode maximizes token savings and avoids the MCP-on-demand `/usage` overhead.

## Complementarity with existing selections (与既有选型的互补定位)
- **code-review-graph** (tirth8205, ENG-2026-0719-002): selection/pagination tier — decides *what* the AI reads (minimal impact scope via Tree-sitter code graph), ~82x median token reduction, <2s incremental updates. → headroom: compression tier — shrinks the *actual content sent out*. They compose as a "selection → compression" chain; different data layers, non-conflicting tool names.
- **Wigolo** (KnockOutEZ/wigolo, ENG-2026-0718-004): local-first MCP web-intelligence server (fetch/extract, zero API key). → headroom compresses what Wigolo fetches. Both local-first MCPs coexist.
- Hermes' own Context Compression Policy governs handoff boundaries (a different layer); headroom compresses the payload reaching the LLM (proxy/transport layer). Complementary, not duplicative.

## Cost & risk (代价与风险)
- Install environment: Python 3.10+ (3.13 recommended for $ billing dashboard); native wheels cover macOS Apple Silicon + Linux only; x86 needs AVX2 for ONNX Runtime; sdist fallback needs local Rust toolchain; enterprise SSL inspection (MITM CA) has known pitfalls (`HEADROOM_TLS_STRICT=0`).
- Vendor/model dependency: binds to own `kompress-v2-base` (HF) + ONNX Runtime; quality may drift as the model changes. Apache 2.0 = no lock-in.
- Token/latency: net positive (compression <1ms). Caveat: MCP-on-demand mode adds `/usage` overhead in Claude Code (MCP tool call/result counts into session context); proxy mode avoids this.
- Maintenance: low-medium (active, dual-package). Fast iteration can cause config drift.
- Reversibility: CCR originals have TTL (MCP 1h / proxy 30min) — not permanent storage. `headroom unwrap` fully reverts MCP registration.
- Privacy: local-first is a plus; only default-on setting is anonymous telemetry beacon (no prompt/code), toggleable via `HEADROOM_BEACON=off`.

## When NOT to adopt
Single-provider native compaction only, short-conversation/prose-heavy workload, or a sandbox that cannot run a local process → limited savings, keep status quo.

## Evidence URLs
Confirmed:
- https://github.com/headroomlabs-ai/headroom — GitHub repo (mechanism, four carriers, install, benchmarks, license, 72.3k stars)
- https://docs.headroomlabs.ai/docs — official docs (compression types, measured savings, CCR/SmartCrusher/CodeCompressor architecture)
- https://docs.headroomlabs.ai/docs/mcp — MCP tools docs (compress/retrieve/stats, stdio/HTTP, proxy vs MCP-only, `/usage` overhead note)

Uncertain:
- https://github.com/headroomlabs-ai/headroom/blob/main/docs/content/docs/mcp.mdx — raw repo mdx (unverified line-by-line vs docs site)
- https://github.com/tirth8205/code-review-graph — token reduction ~82x figures per plur memory ENG-2026-0719-002 (not re-scraped here)
- https://knockoutez.com/wigolo or KnockOutEZ/wigolo — local-first MCP web intelligence; details per ENG-2026-0718-004

Conflicts:
- Official benchmarks are seeded + offline reproducible test data; README says "treat these as a shape, not a promise" — actual savings depend heavily on payload redundancy.
- MCP-on-demand `/usage` overhead partially contradicts the "compress to save tokens" goal; proxy mode has no such issue (headroom's own documented tradeoff).
