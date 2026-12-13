---
status: draft
quality: agent-drafted
created: 2026-09-11
proposer: secretary
approved: false
---

## 2026-12-13 歷史註記

本 draft 建立於 2026-09-11；`workspace/daily` 與 `ornith @ :1234` 已退役。現行工作區是 `/home/eye/workspace-hermes`，cron 在 `cron/`，本地主模型是 `gufo-35b @ :1235`。以下保留歷史原文並就地標註。

## 本地環境與保護路徑

Metadata:
- domain: infra
- source: native memory entry (secretary profile)

Summary:
workspace/daily（歷史目錄；2026-12-13 已遷移到 `/home/eye/workspace-hermes/cron/`，舊 daily 已 archive）是「定向情報推送」cron 工作目錄；新工作檔在 `/home/eye/workspace-hermes/cron/jobs/91d908e7d563/`。本地推理後端現為 `gufo-35b @ <LOCAL_LLM_HOST>:1235/v1`；`<LOCAL_LLM_HOST>:1234` 是舊 ornith 時期。

Protected:
- /home/eye/workspace/hermes-runes-md-wiki（OPC Runes 治理核心 git repo，勿刪）

Note:
- 舊本地模型（ornith-1.5-35b-a3b，歷史）為 reasoning model，max_tokens<~20 會回傳空內容，用 ≥64；現行模型是 gufo-35b。
