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


**2026-12-16 收緊：** `quiet` 的 immediate push 只允許 watchlist 命中（扣除 exclusion）；非 watchlist 高價值只進 fallback queue，不建 P2、不立即推送。Digest 採 hybrid：07:00 pending>=3、pending>=10、最舊>=48h；一天一則、最多 5 條、空 queue 靜默。Forge 專屬 job 沒有 immediate 例外（Forge filter 停用），高價值也進 queue/digest。

## 2026-12-13 — 算力 slot：4 基本 + 2 溢出

**Status:** approved

**Decision:**
- Gufo 35b：6 sessions × 524,288 ctx、MAX_TOKENS 131,072；27b 按需。
- S1 secretary、S2 coordinator、S3–S4 leaf（上限 2）；S5–S6 只在例外或 4 slot 滿載時吸收立即性原生壓縮。
- `max_in_progress=3`、leaf `per_profile=2`、coordinator/secretary 1、`children=1`、tick 30。
- 壓縮 executor 寫死 4、無法主動控制；4+2 是容量緩衝，不是控制手段。

**Impact:** 文件與 SOUL 不應再寫「S5–S6 專用壓縮」或 `per_profile=1`。

## 2026-12-15 — 兩階段相關性過濾與 secretary 上升閘門

**Status:** approved（owner direct feedback）

**Context:** 正向 topic-watchlist 的 `mcp` keyword 命中 Nubank MCP server，產生深研與推送；主人要求把這個 entity 放入不感興趣清單。顯示模式與通知路徑也曾讓 P/W/M/R 進度、P2 預覽與簡體字漏到主人 chat。

**Decision:**
- **執行與呈現分離**：P（任務派發）→ W（工作執行）→ M（合併驗收）→ R（故障恢復）的 chain、gating、assignee 不變；secretary 是唯一對主人往上報的閘門。`quiet`／`digest`／`trace` 只改 secretary 的輸出。
- **兩階段相關性**：正向 `topic-watchlist.json` 保持從寬 keyword；命中後再套 `topic-exclusions.json` 的 entity-level 負向清單。負向清單不得用 `mcp` 這類寬 keyword；以標題／URL／entity terms 精準匹配。
- **排除是二次判斷**：`watchlist_match.py` 回傳 `matched`、`excluded`、`excluded_count`、`unmatched_count`、`total_count`；`matched + excluded_count + unmatched_count == total_count`。被排除者不建 P2、不推送、也不進 fallback 高價值判定。
- **可手動管理**：secretary 以 `watchlist_exclusions.py` 新增／移除 entity exclusion；舊手動欄位 `entity`／`pattern` 由 matcher 相容並正規化。
- **上升價值閘門**：`quiet` 預設；watchlist 命中或 major release／breaking／security／real test／version launch，且與主人 self-hosted／agent／LLM stack 直接相關才交付。純 Ask HN、低分 Show HN、一般消費性發表、同輪已列項不推；不得「挑一則」湊數。
- **P2 無預覽**：建立 P2 的 turn 最終只能 `[SILENT]`；只有 M2 真正完成才可能輸出最終報告。
- **通知路徑都要查**：cron output/filter、M notification handler、persistent session、filter 發送是不同層；每層都要靜默／價值閘門。filter 必須跳過 `[SILENT]`、`已派工`、`chain incomplete`、`[任務交付檢查鍊]`。
- **驗證要對齊實際交付**：以真正送到主人的 final（無 tool_calls 的最後 assistant 訊息）為準；舊 persistent session 需 `/new` 才載入新 SOUL／skills。
- **繁中閘門**：最終輸出不得混簡體；`zh_check.py` 用 OpenCC 比對，檢測簡體與完整英文句。

**Impact:** secretary/coordinator skills、SOUL、cron prompt、watchlist_match、watchlist_exclusions、fanzhong filter 與 hermes-workspace 文件需同步。

## 2026-12-17 — Delivery Check Chain #1–#4 與 cron 建立契約

**Status:** approved（owner direct）

**Context:** Footer 是主人要求用來觀測任務拆分／派發／回歸 secretary 的 audit chain，不是一般進度通知。P/W/M/R、quiet 模式與多個 cron/filter 路徑讓舊的「所有回覆都附 footer」規則互相衝突；另 `hermes cron create` 的 `skills` 預設為空，新 agent cron 不會自動載入 shared rules。

**Decision:**
- **Footer 只在真正交付的 final。** 中間 P/W/M/R、P2 預覽、queue 狀態、無值 cron final 不附 footer。
- **四類：** #1 主人原生任務 final→完整 profile chain＋P/W/M/R card chain；#2 cron 無產出→`[SILENT]`、無 footer；#3 cron 有值得交付產出 final→完整 profile chain＋base/P2/M2 card chain（R 有才列）；#4 fallback digest→只列當次 digest flow（`secretary (direct: fallback-digest; trigger=…; items=N)`），不含歷史 queue chain。
- **格式：** `[任務交付檢查鍊] <profile path>｜<card chain>`；只列實際走過、缺失標 `(chain incomplete)`、不編造；display mode 不改變案類。
- **Digest content：** 只用 queue item 的 `summary`（缺 summary 則 title/URL），不得輸出 `why` 內的 M 卡 id、watchlist、queue provenance；#4 可附一句詢問處理意見。
- **Cron 建立契約：** `hermes cron create` 預設 `skills=[]`；新 agent cron 必須先讀 `cron-job-builder`，並明示附加 `cron-shared-rules` 與 `cron-prompt-templates`；no-agent script job 不掛 skills；建立後用 `cron_job_audit.py` 驗證。
- **自動化界線：** 尚未修改 Hermes `create_job` 自動附加；目前採用「專用 skill＋建立命令＋audit」的提醒與檢查。若未來要 100% 封裝，需另立 core patch 決策。

**Impact:** secretary SOUL/skills、cron prompts、fallback_digest script、cron_job_audit、workspace 文件。

**2026-12-17 16:10 — 非 final 外送通道也要靜默：** 截圖證明只讓 assistant final 回 `[SILENT]` 不夠；owner chat 仍收到 kanban notifier 的 M 卡 ping／附件、gateway tool progress、interim assistant narrative、long-running status 與 gateway restart notice。已關閉：`display.streaming=false`、`display.interim_assistant_messages=false`、`display.tool_progress="off"`、`display.long_running_notifications=false`、`kanban.auto_subscribe_on_create=false`、`feishu.gateway_restart_notification=false`；刪除既有 168 筆 `kanban_notify_subs`（無 active task），未來 M 只用 `wake`，P/W 不訂閱 owner chat。Secretary final 才是唯一向上交付；M 結果／附件／工具進度皆不是交付。

**2026-12-17 16:30–17:00 — all-profile owner gate rollout：** Secretary/coordinator SOUL/skills 已更新；六個 worker SOUL（researcher、opencode-researcher、builder、aeon-builder、writer、runes-holder）加上「board 是唯一交付；owner chat 只收 secretary final；P/W/M/R 卡通知、tool progress、interim narration、streaming、startup notice 都不是交付；不要建立 owner chat subscription」。根目錄 `AGENTS.md` 新增 Owner-facing delivery gate。技能：`kanban-chain-monitoring`、`cron-shared-rules`、`cron-prompt-templates`、`cron-job-builder`、`rocm`、`hermes-upgrade-verify`（v1.4.2）與 coordinator `chain-protocol` 同步。實測 16:17 M 卡 `t_d1ece59f` 訂閱為 `wake` only，無 P/W 訂閱；非 wake 訂閱 0。Gateway 重啟後 M 卡 ping 與 startup notice 均未外送。

## 2026-12-27 — 91d 情報新流程：FTW / Digest / Disposal（只搭配 91d）

**Status:** approved（owner direct，2026-12-27 多輪校準）

**Context:** 舊 91d 是「watchlist 命中立即 P2；非 watchlist 高價值進 fallback queue（5 條/日）」。實際量測 fallback queue 173 條（117 pending、55 digested；36 digested >7d，最舊 pending 5.9d），而 digest 最多 5 條/日。主人先要求 7 天、再改 3 天自動 outdated，並指出「有價值但 2–3 天就自動忽視，7 天仍無需求就移除」；舊流程會讓大量 pending 在未出現前到期。另主人要求「額外關注即時響應清單」：對尚未發布、日期不確定的目標（如新模型）即時追蹤，不為每個目標新增 active cron。

**Decision:**
- **範圍限定**：FTW / Digest / Disposal 只搭配 job `91d908e7d563`；未來其他 cron job 除非主人特別指定，預設不混用。
- **三角色**：active = 91d 每 **3h** 掃描；passive = Watchlist 命中只進 Digest（不 immediate）；semi-active = **Fast-Track Watchlist（FTW）**，主人額外指定、命中即時 P2／報告，不新增 cron。
- **分流（1a–1d）**：Disposal 命中 → 丟棄；FTW 命中 → `ftw_hit`；Digest 已有 → D0 不變、只有 material update 才更新調查；watchlist 命中 → 新 Digest D0（自動 P2）；非 watchlist → Disposal。D0 永不因重複／更新／push 而改變。
- **Digest**：D0+72h → Disposal；每日 **07:00 / 19:00** 推送全部 active（**不設 5 條上限**）；主人回覆 `閱`／`已閱`、`已閱 N`、`深研 N`、`保留 N`、`忽略 N`、`已處理 N`；無回覆到期進 Disposal。
- **Disposal**：只存 dedup metadata；30 天 TTL（`keep=true` 不自動過期）；舊 fallback 173 條轉入。
- **FTW**：預設 30 天（可自訂 `expires_at`）；`fast_track_probe.py` 支援 Hugging Face / GitHub / RSS / URL；命中 → 即時 P2 → M2 報告 → 處理完自動 Disposal；到期／取消／保留亦進 Disposal。
- **Auto retention**：自動調查 sessions／報告／work 檔 3 天 TTL；`pinned`／`.keep` 保護；owner chat、Disposal metadata、手動 `hermes-session-archive` 不動。
- **退役**：`4e1a` 繁中後置過濾器、`f1d` Fallback Digest Queue paused；`pushed_items`、`auto_routing_pending`、fallback queue、3 天 91d 輸出保留退役；舊 >3d eval 報告 38 項先移 retired archive。
- **max_tokens 校正**：Hermes v1.1.1 不讀 legacy `agent.max_tokens`；`gufo-35b` 上游 524288/131072；監測常數校正，legacy 設定移除。
- **實測**：2026-12-27 16:58 新 prompt 建 P；17:40 M 完成；17:43 intake；19:00 Digest Push 實際送出一則（`notification_count=1`）；cron doctor 5 active 無誤。

**Impact:** secretary SOUL/skills（`intel-91d-flow`）、91d prompt、cron jobs（`c0873d88e5f1`、`d45d114d1753`）、`cron/shared/intel/` 狀態、workspace/opc-deploy docs、field-notes case 與 playbook 0054。

## 2026-12-27 晚間–12-29 — 91d ownership 校正、silent guard、FTW live 與 watchdog 修正

**Status:** approved（owner direct；2026-12-27 晚間上線，2026-12-29 補 dependency-gating 修正）

**Context:** 新流程初期文件把 M/M2 handler 寫在 91d cron，但實際 M/M2 wake 進主 secretary owner chat session；91d `deliver=local` 無法交付 immediate。主 secretary 在 M wake 後曾送出「內部摘要 + `[SILENT]`」，gateway 仍外送 482/418 chars。12-29 又觀察到 default `kanban-report-watchdog` 把等待 running W 的 M 誤報為 coordinator 排隊。

**Decision:**
- **Ownership（A 方案）**：M/M2 wake 由**主 secretary**處理：`intel_store.py intake`、建 P2、FTW immediate 交付、Digest attach／dispose。**91d cron 只負責每 3h 建 P 派掃描**；不 intake、不建 P2、不送 Digest。P body 必須保留 M→secretary handoff。
- **Owner-facing silent guard**：gateway 對 internal notification／machinery turn 使用寬鬆 `is_autonomous_silence_response()`；human turn 維持 exact-only。內部註記 + `[SILENT]` 不外送；36 tests passed；19:56 live 精確 `[SILENT]`；patch：`hermes-agent-opc-deploy/patches/silent-guard-internal-wake-20261227.patch`。
- **FTW 修正**：同一 FTW 只留一個 active hit；`hit`/`researching` 也會到期；晚到 M2 fulfill 沿用既有 Disposal；probe 加 RSS/URL freshness；`intake` 支援 `body_snippet` fallback；watchlist 載入失敗 fail-loud。
- **健康監控／失敗告警**：`81910c46118d` 改名 `cron-health-watchdog`，監控 91d／Digest Push／Auto retention、stale execution、逾期排程與 watchlist/intel JSON；Digest Push／Auto retention／health watchdog 的 `failure_deliver=feishu`。Digest Push 加 `MAX_MESSAGE_CHARS=3800` 分批保護。
- **FTW live（12-27 21:34）**：CNN one-shot target 經 91d → probe → M intake → P2 → M2 → fulfill → owner 即時報告全鏈完成；FTW 清空。Digest 自動 P2 已於 12-28 產生兩份報告。
- **Watchdog 修正（12-29）**：default `kanban-report-watchdog` 不再把 dependency-gated 的 M（等 running W）當成 coordinator 排隊；只對可 claim 或 running 卡做 digest；測試＋11:25 live silent。
- **現行狀態（12-29 11:35）**：Digest 3 active（2 completed／1 investigating）、Disposal 227、FTW 0；secretary 5 active＋default kanban watchdog。

**Impact:** `intel-91d-flow` skill、secretary/coordinator SOUL、91d prompt、`cron_health_watchdog.py`、`kanban_report_watchdog.py`、gateway patch、workspace/opc-deploy 文件、field-notes 新 case。
