# Decisions

Status: seed

## Purpose

Reviewed decisions that should be available for future recall.

## Format

Use short dated entries with context, decision, rationale, and impact.

---

## 2026-12-13 — 記憶層定位：native / OpenViking / Runes

**Status:** approved（owner direct recalibration）

**Context:** Plur 已於 2026-11-26 移除，OpenViking 接手跨 profile 經驗層；Runes 仍是 governed canonical KB。

**Decision:**
- Hermes native memory：profile-local，放身份、偏好、任務筆記；不是 canonical。
- OpenViking：**episodic/experience layer**，跨 profile 共享；可快寫、可過期、可矛盾；是 evidence，不是 canonical；provider 可替換（Plur → OpenViking → 未來可能 SAG 類技術）。
- Hermes Runes MD Wiki：**canonical governed KB**；只有 human approval + runes-holder/forge 可寫。
- 衝突時 Runes 贏；OV 舊條目標 superseded，不靜默刪除。

**Impact:** profile SOUL 的 Memory Boundary 應以這三層描述，不再使用 Plur。

## 2026-12-13 — 工作流：native gating + cron 只觸發

**Status:** approved

**Decision:**
- coordinator 採 dispatch-and-exit：P（任務派發）→ W（工作執行）→ M（合併驗收）；P 完成即退出，不輪詢。
- W（工作執行）失敗由 watchdog 建 R（故障恢復）卡，coordinator 在 M（合併驗收）被 promote 後才 merge。
- cron 全部由 secretary 管理；預設 `[cron-route: coordinator]`，只建 P、不自己做研究；只有明確 direct 的 job 才由 secretary 處理。
- 情報/Forge 掃描走 coordinator→researcher；watchlist 命中再建 P2（任務派發）深研。

**通知價值閘門：** P/W/R 背景；M（合併驗收）完成只喚醒 secretary 做價值判斷。顯示模式由 secretary 控制：`quiet`（預設，有價值才一則摘要）、`digest`（一次任務摘要＋chain）、`trace`（一次事件時間線，TTL 到期回 quiet）；舊 alias normal/detail/debug-live。

**固定命名：** P（任務派發）、W（工作執行）、M（合併驗收）、R（故障恢復）；狀態另寫 `running` / `gated` / `done` / `blocked`。首次出現用全名，同段後續可簡寫。

**Impact:** coordinator/secretary SOUL 的舊輪詢、`per_profile=1`、CLI 建卡段落需同步。

## 2026-12-13 — 算力 slot：4 基本 + 2 溢出

**Status:** approved

**Decision:**
- Gufo 35b：6 sessions × 524,288 ctx、MAX_TOKENS 131,072；27b 按需。
- S1 secretary、S2 coordinator、S3–S4 leaf（上限 2）；S5–S6 只在例外或 4 slot 滿載時吸收立即性原生壓縮。
- `max_in_progress=3`、leaf `per_profile=2`、coordinator/secretary 1、`children=1`、tick 30。
- 壓縮 executor 寫死 4、無法主動控制；4+2 是容量緩衝，不是控制手段。

**Impact:** 文件與 SOUL 不應再寫「S5–S6 專用壓縮」或 `per_profile=1`。
