# Hermes Runes Change History

Status: P0 baseline

## Purpose

This file records structural Markdown wiki changes.

It exists to support:

- freshness awareness
- relationship tracking
- structural recovery
- policy evolution awareness
- future consistency probes

## Scope

This file should record:

- create file
- create objective namespace
- create objective file
- rename file
- move file
- archive file
- delete file
- promote file
- split/merge operation
- index repair
- policy update

This file should not record:

- ordinary RAG recall
- context build
- answer generation
- full prompts
- raw memory dumps
- secrets

## Baseline Event Format

```text
[YYYY-MM-DD HH:MM TZ]
TYPE: <event-type>
PATH: <path>
DETAILS: <summary>
```

## Initial Events

[2026-06-01 00:00 UTC]
TYPE: POLICY_UPDATE
PATH: wiki/_system/
DETAILS: Initial P0 governance policy baseline created.

[2026-12-06 11:17 +08:00]
TYPE: PROMOTE
PATH: wiki/freelancer/operating-style.md
DETAILS: Promote approved forge proposal forge-20261206-014805-d0431040 (v0.23.6 operational rules R1-R6) into operating-style.md. Manual promote per wiki-operation-policy (promote tooling Reserved/P1); user-approved via Lark 2026-12-06.

[2026-12-06 11:17 +08:00]
TYPE: PROMOTE
PATH: wiki/freelancer/services.md, wiki/freelancer/local-environment.md
DETAILS: Promote approved forge proposal forge-20261206-014805-10aa84a6 (platform toolset pitfalls + compression routing final state -> services.md; component locations -> local-environment.md). Manual promote per wiki-operation-policy (promote tooling Reserved/P1); user-approved via Lark 2026-12-06.

[2026-12-06 16:15 +0800]
TYPE: POLICY_UPDATE
PATH: wiki/_system/runes_shield_contract.md
DETAILS: Codify promote exception (manual elevate) per 2026-12-06 operations audit of runes-holder runs: valid only with user approval + one-time token + change-history entry + inbox promoted markers + sanitize scan; self-expires when forge.py promote ships. Companion updates outside repo: runes-holder SOUL.md (promote exception + shell channel rule), hermes-runes-wiki skill v1.1.0.

[2026-12-06 17:00 +0800]
TYPE: POLICY_UPDATE
PATH: wiki/_system/runes_shield_contract.md
DETAILS: Expire promote exception (manual elevate): forge.py promote wrapper shipped (commit a787f16) — token-gated body write, operation manifest, file lock; controlled write surface now create-flat|approve|reject|promote. Precedent: fa15766 / 5a98506; shield contract self-expiry clause.

[2026-12-13 06:00 +08:00]
TYPE: POLICY_UPDATE
PATH: wiki/_system/source-priority.md, wiki/_system/memory-policy.md, wiki/_system/agent-operation-guide.md, wiki/_system/runes_agent_guidance.md, wiki/_system/access-boundary.md, wiki/freelancer/decisions.md, wiki/freelancer/local-environment.md, wiki/freelancer/services.md, wiki/freelancer/operating-style.md, wiki/freelancer/opc/*/README.md
DETAILS: Owner-authorized direct architecture recalibration (normally governed via runes-holder): native memory / OpenViking episodic (replaceable provider) / Runes canonical; remove Plur; 4+2 Gufo slot wording; native-gating and cron routing; per-role memory/workflow boundaries. Source edits made directly under explicit owner authorization for this recalibration; normal governed-write boundary remains unchanged.
[2026-12-13 11:55 +0800]
TYPE: POLICY_UPDATE
PATH: wiki/_system/change-history.md, wiki/freelancer/forge-inbox/draft-B-local-environment.md
DETAILS: Owner-authorized direct cleanup after workspace rename (`/home/eye/hermes-workspace` -> `/home/eye/workspace-hermes`). Annotated the historical draft-B so its old `workspace/daily` / `ornith @ :1234` references are clearly historical; current cron lives under `workspace-hermes/cron`, current local model is gufo-35b @ :1235. No canonical decision was reversed.
[2026-12-13 12:00 +0800]
TYPE: POLICY_UPDATE
PATH: wiki/freelancer/services.md
DETAILS: Owner-authorized direct cleanup: document the dedicated `runes-memory-postgres` (PG18.7 + pgvector 0.8.7, :5433) and bge-m3 1024-d embedding path. This closes the gap where Runes' current retrieval backend was not represented in the canonical services page; no secret values recorded.
[2026-12-13 12:25 +0800]
TYPE: POLICY_UPDATE
PATH: wiki/freelancer/local-environment.md
DETAILS: Hermes Agent updated v1.0.0 -> v1.0.3 (0d1146454c). Feishu left core; secretary now uses official `feishu` plugin 2.0.1, with feishu_doc/feishu_drive provided natively on the Feishu platform. Gateway/Lark/cron verified after restart.

[2026-12-13 18:55 +0800]
TYPE: POLICY_UPDATE
PATH: wiki/freelancer/services.md, wiki/freelancer/local-environment.md, VERSION
DETAILS: Synced wiki release to v1.0.3. Recorded Docker stack upgrades (SearXNG 2026.12.12, Redis 8.12.2, OpenViking 0.5.8, llama.cpp b13235, pgvector 1.0.0, Firecrawl v2) and local web routing/fallback source-label policy. coordinator/runes-holder web tools hard-disabled; other worker/research profiles use local SearXNG/Firecrawl with disclosed fallback.

[2026-12-13 20:10 +0800]
TYPE: POLICY_UPDATE
PATH: wiki/freelancer/decisions.md, wiki/freelancer/opc/*/README.md
DETAILS: Standardized kanban card labels: P（任務派發）, W（工作執行）, M（合併驗收）, R（故障恢復）. First mention uses the full label; later mentions may use the letter. Status remains separate (running/gated/done/blocked). Synced to active skills and SOULs; no data or permission change.

[2026-12-14 15:10 +0800]
TYPE: POLICY_UPDATE
PATH: wiki/freelancer/decisions.md
DETAILS: Cron/kanban notification policy changed from "M always reports" to a value gate: P/W/R stay background; M completion wakes secretary only for a value decision, valuable results produce one final digest, no-value turns stay SILENT. debug_chain=true is opt-in for verbose P/W/M/R.

[2026-12-14 16:00 +0800]
TYPE: POLICY_UPDATE
PATH: wiki/freelancer/decisions.md
DETAILS: Canonical display modes renamed to quiet / digest / trace (aliases normal / detail / debug-live); trace carries a TTL and auto-expires to quiet. Secretary owns upward message filtering; P/W/M/R workflow and profile execution are unchanged.

[2026-12-15 16:20 +0800]
TYPE: POLICY_UPDATE
PATH: wiki/freelancer/decisions.md
DETAILS: Added two-stage relevance filtering: broad positive topic-watchlist, then entity-level topic-exclusions as a secondary filter. Secretary is the sole upward gate; chain execution is unchanged. Recorded quiet value gate, P2 no-preview rule, notification-path checks, legacy schema compatibility, and OpenCC-based Traditional Chinese gate.

[2026-12-16 10:40 +0800]
TYPE: POLICY_UPDATE
PATH: wiki/freelancer/decisions.md
DETAILS: Tightened quiet delivery to watchlist-only immediate pushes. Non-watchlist high-value items go to a fallback queue with hybrid digest (07:00 pending>=3, threshold 10, max age 48h, max 5, one/day, silent when empty). Forge has no immediate exception; high-value Forge results also queue.

[2026-12-17 09:50 +0800]
TYPE: POLICY_UPDATE
PATH: wiki/freelancer/decisions.md
DETAILS: Defined Delivery Check Chain cases #1-#4: full footer only on delivered finals (#1/#3), no footer for silent/no-output (#2), current digest-flow-only footer for fallback digest (#4). Footer is not for intermediate P/W/M/R, P2 previews, or queue status. Added cron creation contract: agent jobs must attach cron-shared-rules + cron-prompt-templates via cron-job-builder; audit script verifies.

[2026-12-17 16:10 +0800]
TYPE: POLICY_UPDATE
PATH: wiki/freelancer/decisions.md
DETAILS: Final-only silence was insufficient: kanban notifier pings, tool progress, interim assistant messages, long-running status and gateway startup notices were also reaching the owner chat. Disabled those channels; kanban auto-subscribe off; existing subscriptions deleted; future M wake-only.

[2026-12-17 17:00 +0800]
TYPE: POLICY_UPDATE
PATH: wiki/freelancer/decisions.md
DETAILS: Rolled the owner-delivery invariant across all worker SOULs and root AGENTS.md. Worker board delivery vs secretary final; no P/W subscriptions; M wake-only; no non-final owner channels. Skills and coordinator protocol updated.

[2026-12-20 03:20 +0800]
TYPE: ENVIRONMENT_UPDATE
PATH: wiki/freelancer/local-environment.md, wiki/freelancer/services.md
DETAILS: Hermes Agent aligned to v1.0.7 (364f6582025d). OpenViking v0.5.9 / Hermes plugin 3.0.2 bridge and MCP restored; automatic context and idle extraction enabled; VLM switched to multimodal gufo-35b, qwen3vl-2b (1935) and its model files retired; max_concurrent=2, max_tokens=131072. Default Hermes profile remains native/built-in.

[2026-12-27 03:10 +0800]
TYPE: ENVIRONMENT_UPDATE
PATH: wiki/freelancer/local-environment.md, wiki/freelancer/services.md
DETAILS: Hermes Agent v1.1.1 (4f19896848cf); OpenViking v0.6.0 / plugin+bridge 3.0.7 / 18 MCP tools; plugin catalog still pins 3.0.2 (do not run plugin update until aligned). SearXNG 2026.12.26-34c191342, llama.cpp b13719, Firecrawl build 2026-12-22; Firecrawl local provider patch restored after v1.1.1 update; .217 restored.

[2026-12-27 19:15 +0800]
TYPE: POLICY_UPDATE
PATH: wiki/freelancer/decisions.md, wiki/freelancer/services.md, wiki/freelancer/local-environment.md
DETAILS: 91d intel flow only (job 91d908e7d563) moved to every 3h + FTW / Digest / Disposal: watchlist hits enter Digest (D0+72h, pushed 07:00/19:00 all-active, no 5-item cap); owner replies ack/research/keep/ignore/processed; non-watchlist -> Disposal 30d; FTW semi-active default 30d, immediate P2 on hit, no new cron, auto Disposal on fulfillment; auto investigation artifacts 3d TTL; fallback queue 173 migrated to Disposal; legacy filter 4e1a and fallback digest f1d paused/retired; pushed_items/auto_routing_pending retired; max_tokens corrected to upstream 512K/128K and legacy agent.max_tokens removed. Live 2026-12-27: M 17:40 -> intake 17:43 -> 19:00 digest push delivered.

[2026-12-27 21:40 +0800]
TYPE: POLICY_UPDATE
PATH: wiki/freelancer/decisions.md, wiki/freelancer/services.md
DETAILS: 91d ownership corrected (A): M/M2 wake handled by main secretary; 91d cron only builds scan P. Owner-facing silent guard patch for internal notification/machinery turns (human exact-only; 36 tests; 19:56 live exact [SILENT]). FTW state-machine/probe fixes; cron-health-watchdog replaces 91d-only watchdog; Digest Push/Auto retention/health watchdog failure_deliver=feishu; Digest Push multi-message guard. FTW one-shot live validation completed 21:34 (owner received report; FTW cleared).

[2026-12-29 11:45 +0800]
TYPE: POLICY_UPDATE
PATH: wiki/freelancer/decisions.md, wiki/freelancer/services.md
DETAILS: Default kanban-report-watchdog corrected: dependency-gated todo/ready (M waiting on running W) is no longer reported as coordinator queue; 08:25 false positive traced to W taking 15m54s; 11:25 live silent. Current state 12-29 11:35: Digest 3 active (2 completed, 1 investigating), Disposal 227, FTW 0; Digest auto P2 live verified by 12-28 reports.
