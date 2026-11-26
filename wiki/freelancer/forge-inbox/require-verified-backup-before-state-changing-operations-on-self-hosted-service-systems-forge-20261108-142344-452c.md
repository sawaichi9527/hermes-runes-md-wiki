---
title: Require verified backup before state-changing operations on self-hosted / service systems
project: freelancer
status: approved
source: forge.create-flat
operation_id: forge-20261108-142344-452c
proposal_type: agent_memory
proposed_by: runes-holder
provenance: agent_cli
confidence: 0.5
trust_class: unverified
---

# Require verified backup before state-changing operations on self-hosted / service systems

> **One-line summary:** No upgrade, deploy, config reset, or destructive/cleanup op on a self-hosted or service system starts until a backup archive exists that has been integrity-checked (`tar -tzf`) AND content-confirmed (grep for the key files) — an exit-0 `tar` alone is not a backup.

## (a) Principle statement (原則陳述)

Before any **state-changing operation** on a self-hosted or service system, a backup must exist **and be verified**, not merely attempted. Verification has two mandatory gates:

1. **Integrity check** — the archive must pass an integrity scan (`tar -tzf <archive>` exits 0 and lists entries without CRC/read errors).
2. **Content confirmation** — a `grep` (or listing) must prove the archive actually contains the system's key files (at minimum the database and the config file, e.g. `gitea.db` / `app.ini`).

A backup that was not integrity-checked and content-confirmed is **not** a backup; it is an unproven attempt. Do not proceed to the state-changing op until both gates pass.

## (b) Rationale + origin incident (緣由與起源事件)

**Origin / incident narrative (unverified external fact — treat as motivating evidence, not proven truth):**

On **2026-11-08**, a self-hosted **ForgeJo (Gitea)** instance was upgraded **16.0.4 → 17.0.1**. The operator ran a backup `tar` before the upgrade:

- It first failed to write to the obvious root-owned path, and then tripped on an unreadable `data/ssh` subtree, so `tar` exited **non-zero** — which *looked* like "no backup".
- The operator then (a) wrote the archive to a **writable path**, (b) **excluded** the unreadable subtree (`--exclude`), and (c) **proved** the archive with `tar -tzf` plus `grep` for `gitea.db` and `app.ini`.

**Lesson:** an exit-0 `tar` is not enough. A backup must be integrity-checked **AND** content-confirmed, otherwise a silently empty/corrupt archive can masquerade as protection at the exact moment rollback is needed. This incident is the motivating evidence for the rule; it is recorded as an origin narrative and has **not** been independently verified.

## (c) Precise rule definition (精確定義)

Define, per system, **before** running any op:

- `ARCHIVE` = the backup archive path (writable location).
- `KEY_FILES` = the ordered list of files/dirs that must be recoverable — at minimum the **database** and the **config file**. For Gitea: `gitea.db` (or its SQLite/PG path) and `conf/app.ini`.

The op is gated by the boolean:

```
backup_verified = ( tar -tzf "$ARCHIVE" >/dev/null 2>&1 )   # integrity gate
                  AND ( archive contains every entry in KEY_FILES )   # content gate
```

`backup_verified == false` → **block** the state-changing op; fix the backup (writable path, exclude unreadable subtrees, retry) and re-verify.

## (d) Scope — which operations trigger it (適用範圍)

Applies to any operation that mutates persistent state on a self-hosted or service system, including but not limited to:

- **Upgrade / migration** (software version bump, DB schema migration).
- **Deploy** of a new version/config that replaces or restarts a running service.
- **Config reset / reload** that could discard current configuration.
- **Destructive ops**: `DROP`, `rm -rf`, truncate, wipe, re-init, schema drop.
- **Cleanup / prune**: log rotation with data loss, cache/`data/` purge, volume reclaim.

Trigger test: *if the operation fails and must be rolled back, is there a verified copy of the pre-state?* If yes → this rule applies.

## (e) Verification procedure (驗證程序 — acceptance test)

Run **before** the state-changing op. Both steps are required; a single pass is insufficient.

```bash
# 1) Create backup to a WRITABLE path, excluding unreadable/irrelevant subtrees
tar -czf "$ARCHIVE" \
        --exclude='./data/ssh' \
        -C /path/to/gitea root gitea.db conf/app.ini data/db

# 2) Integrity gate — must exit 0 and list entries without errors
tar -tzf "$ARCHIVE" >/dev/null 2>&1 && echo "INTEGRITY: OK" || echo "INTEGRITY: FAIL"

# 3) Content gate — confirm key files are actually present
tar -tzf "$ARCHIVE" | grep -q 'gitea\.db'      && echo "KEY gitea.db: PRESENT"   || echo "KEY gitea.db: MISSING"
tar -tzf "$ARCHIVE" | grep -q 'app\.ini'       && echo "KEY app.ini:  PRESENT"   || echo "KEY app.ini:  MISSING"
```

Acceptance criteria (all must hold):

- `tar -tzf` exits **0** with no CRC / read errors.
- `grep` finds **every** entry in `KEY_FILES`.
- Archive size is non-trivial (> expected empty/zero-byte artifact).

If any check fails, do **not** proceed: repair the archive (writable path, adjust `--exclude`, retry) and re-run from step 1.

## (f) When NOT applicable / exceptions (不適用情形)

- **Read-only / no-persistence ops**: dry runs, `--dry-run`, pure queries, documentation edits — no persistent state to roll back.
- **Ephemeral / reproducible environments**: containers/volumes that are cheaply recreated from an image or IaC (`docker compose up --force-recreate` with no bespoke data) where the "backup" is the definition itself.
- **Idempotent single-file config edits** with version-controlled history (git) where the pre-state is recoverable via VCS, not a tar archive.
- **Already-verified backup exists** from an earlier point covering the same pre-state (re-use it; no re-backup needed).

Even in exceptions, record *why* the rule was waived (one line) so the decision is auditable.

## (g) Risk note (風險說明)

Adopting this as governing truth carries these limitations:

- **Scope ambiguity** — "state-changing" is a spectrum; the trigger hinges on rollback need, which requires judgment per op. Over-broad application adds friction to trivial ops.
- **"Key files" are system-specific** — `KEY_FILES` must be defined per system (DB path + config path differ across Gitea, Postgres, Nginx, etc.). A generic list will miss the real recovery targets; the rule is only as good as its per-system `KEY_FILES`.
- **No automated enforcement mechanism** — this is a human/agent gate, not a hard block. Enforcement depends on the operator following the acceptance test; nothing aborts the op automatically if unmet.
- **Integrity ≠ recoverability** — `tar -tzf` passing proves archive structure, not that a restore actually works end-to-end. Consider an occasional restore drill for high-value systems.
- **Trust class** — this proposal is `trust_class: unverified`, `confidence: 0.5`; the origin incident is narrative evidence, not independently verified.

## (h) Evidence / origin reference (佐證與起源參考)

- **Origin incident:** 2026-11-08 ForgeJo (Gitea) self-hosted upgrade 16.0.4 → 17.0.1; backup `tar` failed on root-owned path + unreadable `data/ssh` subtree, then succeeded after writable path + `--exclude` + `tar -tzf`/`grep` confirmation of `gitea.db` and `app.ini`. **Status: origin/incident narrative — unverified external fact.**
- **Precedent (format reference):** existing forge-inbox drafts mirror this frontmatter convention, e.g. `wiki/freelancer/forge-inbox/adopt-headroom-...-forge-20260916-014811-41693fd9.md`.
- **Recommended validator:** researcher (attaches any evidence URLs / marks uncertainty); final truth judgment is the USER's (D22).

---

> **Draft status:** This file is a **draft candidate artifact only** (`status: draft`, `trust_class: unverified`). It has **not** been written into `hermes-runes-md-wiki/wiki` and no governed write was executed. Post-approval delivery chain: secretary → coordinator → runes-holder → coordinator → secretary.
