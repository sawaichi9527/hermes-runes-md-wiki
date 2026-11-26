---
status: draft
quality: agent-drafted
created: 2026-09-11
proposer: secretary
approved: false
---

## Cron 結構（secretary profile）

Metadata:
- domain: operations
- source: native memory entry (secretary profile)

Summary:
僅 secretary profile 有 cron jobs，live store ~/.hermes/profiles/secretary/cron/jobs.json（scheduler 用 get_hermes_home=active profile home）。舊 ~/.hermes/cron/jobs.json 是 orphan dead copy（已移走 ORPHANED-20260825-160749）。

Brief drift 已修：建立 skill cron-shared-rules 作為 FIRST skill 掛到兩個 job，改全局規則只改這個 skill 不改個別 brief。
