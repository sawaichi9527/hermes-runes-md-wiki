# Freelancer Workspace

This is the active local workspace for this installation.

## Purpose

This workspace stores user-approved, durable Markdown memory for the current host/user context.

## Boundaries

- Store curated project notes, preferences, operating style, decisions, services, and long-term objectives.
- Do not store real secrets, tokens, passwords, API keys, private keys, or raw sensitive logs.
- Draft or unreviewed memory should enter through `forge-inbox/` first.
- Operate the OPC 8-profile set (secretary/coordinator/researcher/writer/builder/runes-holder/aeon-builder/opencode-researcher) with native kanban gating and the memory boundaries in `decisions.md`.

## Files

- `preferences.md` — user preferences and habits.
- `operating-style.md` — preferred working style and collaboration conventions.
- `local-environment.md` — non-secret local environment notes.
- `research-sources.md` — preferred source and research notes.
- `rss-subscriptions.md` — RSS or subscription source notes.
- `long-term-objectives.md` — long-term goals and direction.
- `services.md` — reviewed local service notes.
- `decisions.md` — reviewed decisions.
- `forge-inbox/` — governed draft proposal inbox.
- `opc/` — per-role OPC pages and memory/workflow boundaries.

## Default workspace seed boundary

This directory is the current local workspace instance.

For documentation and fresh-install defaults, treat it as:

```text
wiki/<workspace slug>/
```

`freelancer` is only the workspace slug used by this demonstration PC.

Default workspace memory should include curated workspace files such as preferences, operating style, local environment, services, decisions, research sources, and long-term objectives.

Milestone files such as `verification-m*.md` are development / release evidence and should not be part of the default runtime workspace Markdown seed. Keep them under `dev/wiki-history/<workspace slug>/verification/` instead.

## Change Log

- 2026-06-17: Removed active OPC workspace overlay references from the runtime workspace README after the mainline returned to the single-agent / agent-agnostic baseline.
- 2026-12-13: Restore OPC 8-profile architecture references; add `opc/` namespace and memory boundaries.
- 2026-12-27: 91d intel flow (FTW / Digest / Disposal; 3h scan; 07:00/19:00 digest; 3d/30d TTL); legacy filter/fallback retired. Details in `decisions.md` and `services.md`.
- 2026-12-27 晚間–12-29: 91d M/M2 ownership moves to main secretary; gateway silent guard for internal wakes; cron-health-watchdog; FTW live verified; Digest auto P2 verified; dependency-gated watchdog fix.
