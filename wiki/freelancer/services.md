# Services

Status: seed

## Purpose

Reviewed notes about local services used by this workspace.

## Safety

Do not store real secrets, tokens, passwords, or private service credentials.

---

## Scheduled Tasks

### 定向情報推送 (job_id: 91d908e7d563)

- **類型**：定時情報掃描與推送（cron job）
- **頻率**：每 90 分鐘
- **狀態**：active（2026-12-13 校正）
- **建立日期**：2026-06-17
- **掃描範圍**：HN front page、RSS、llama.cpp / MCP SDK / Ollama releases（由 coordinator→researcher 執行）
- **路由**：`[cron-route: coordinator]`；secretary 只建 P、不自己掃描；watchlist 命中再建 P2 深研
- **推送規則**：每次只推一件最值得知道的事；沒有值得推的完全靜默（不發「今日無重大變化」）；不重複 seen_items 事件；深夜非緊急不吵
- **狀態追蹤**：`/home/eye/workspace-hermes/cron/jobs/91d908e7d563/state/state.json`（run_count / pushed_count / elapsed / tools_used / seen_items）；已推台账同目錄 `pushed_items.json`
- **交付目標**：P/M notify 回報至 Feishu；watchlist 未命中時由 secretary 推送一則

---

## 平台工具集（platform_toolsets）陷阱與升後稽核

Status: approved（2026-12-06 自 forge-inbox 提案 elevate；提案 forge-20261206-014805-10aa84a6）

### 陷阱：複合工具集靜默變空（Feishu 事故）

- **症狀**：Feishu 對話中模型只「說要做」而不執行（写出 `Bash: ls ...` 的文字但從不執行）；LM Studio 端無任何 prefill/decode，`finish_reason=stop`，hermes 把文字當成最終答案。
- **根因鏈**：`DEFAULT_CONFIG.platform_toolsets` 無 `feishu` 條目；feishu 外掛 `platform_kwargs()` 未傳 `default_toolset` → 回退 `hermes-feishu`；v0.23.6 把 feishu 移出 core，外掛只註冊 `feishu_doc` / `feishu_drive` 兩個工具、無複合工具集 → `resolve_toolset('hermes-feishu')` 回空集合 → `agent.tools = []`。CLI 不受影響（`platform_toolsets.cli` 有完整清單）。
- **壞的時間點**：v0.23.5 → v0.23.6（2026-12-04 checkout `a6d60eda`）。v0.23.6 新增 `tools/toolsets.py` 層，平台預設工具集改為 `hermes-<platform>`。舊 session 續接沿用舊工具快照（仍正常），新開 session 全部 0 工具；換模型無效 → 非模型問題。
- **修法**：在設定加入明確的 `platform_toolsets.feishu` 清單（16 個 toolset）。驗證：`_get_platform_tools(cfg,'feishu')` → 16 toolset → 18 schema；§2.7 稽核矩陣最終實測 24 個工具（含 `skills_list`、`terminal`、`feishu_doc`、`feishu_drive`）。備份：`*.bak-20261205-feishu-tools`。

### 教訓（判準）

1. 平台工具集是獨立設定：`toolsets` / `platform_toolsets.<platform>` 決定每個介面拿到什麼工具；CLI 正常不代表 gateway 正常。
2. 複合工具集（`hermes-<platform>`）解析不到時會靜默變成 0 個工具；模型不會報錯，只會「講得像有工具」。
3. 判斷方法：查 session 的 `messages` 有沒有 `role='tool'`，比看模型回覆可靠得多。

### 升後稽核清單（v0.23.6 實測，2026-12-05）

每次大版更新後建議重跑平台工具矩陣（實際解析值）：

| 平台 | 工具數 | 狀態 |
|---|---|---|
| cli | 31 | ✅ |
| feishu | 24 | ✅（本次修正後） |
| weixin / qqbot / telegram / discord / whatsapp / slack / signal | 41–43 | ✅（複合有註冊） |
| homeassistant | 0 | ⚠️ 已啟用但複合未註冊；使用者確認未使用，故不補設定（日後啟用前照 feishu 方式補 `platform_toolsets.homeassistant`） |
| teams / google_chat / yuanbao / desktop | 0 | 外掛未安裝／非真實平台，暫不影響 |
| api-server | 24 | ✅ |
| cron | 41 | ✅ |

`hermes doctor` 發現的事項（2026-12-05 22:20）：

- `auxiliary.compression.provider 'main'` 被 doctor 判為無法解析是已知誤報（Issue #132536，修復 PR #132539）；改用 `auto` 反而踩 Issue #143315 → 維持 `main`。
- `custom_providers` 3 筆過時條目已清除；orphan alias `nim-researcher` 已移除；`homeassistant` / `qqbot` 外掛已停用（未使用；`hermes plugins disable <name>`，一次只能一個）。

一句話：升級後最容易中的是「平台工具集靜默變空」——不報錯、模型只會描述而不執行。判斷法：看 session 的 `messages` 有沒有 `role='tool'`。

---

## 壓縮路由（auxiliary.compression）最終狀態（2026-12-05 定案）

Status: approved（2026-12-06 自 forge-inbox 提案 elevate；提案 forge-20261206-014805-10aa84a6）

- **本地 compactor 已移除**：`llama-vk-compactor`（Qwen3.5-4B @ `127.0.0.1:1936`，ctx 32768）與其 2.6 GB 模型都已移除；本機 llama 完全不參與壓縮。
- **路由**：`auxiliary.compression.provider: main`、`timeout: 300`。`main` = 跟隨該 profile 自己的主模型（不是跟隨 default）。2026-12-13 現況：aeon-builder → `aeon`（DGX）；opencode-researcher → `deepseek-v4.1-flash`（opencode-go 雲端）；其餘 6 個 → `gufo-35b` @ LiteLLM `http://<LAN-IP>:1235/v1`。
- **比例門檻**：`threshold: 0.75`（= 512K 以下視窗的強制地板）；`threshold_tokens` 已移除（null = 純比例）。
- **觸發點**：名目 393,216 = 524,288 × 0.75；實際 trigger 會扣掉 `max_tokens`：64K → 344,064、32K → 368,640。
- **`provider: main` 的好處**：換主模型時壓縮的執行模型自動跟著換，不需要再單獨改一次。
- **驗證狀態：尚未實測** —— 門檻高達 344,064／368,640 tokens，目前沒有 session 累積到那個長度；`~/.hermes/compaction-metrics.jsonl` 最後一筆仍是 `2026-11-30`、`backend: "compactor-4B(local)"`（舊服務紀錄）。觸發後該檔的 `backend` 欄位應變成主模型的識別字串；若日誌出現 `Falling back to main model ... for compression`，代表 auxiliary 路由仍有問題。
- 若日後覺得壓縮拖慢對話：把 `auxiliary.compression` 指向專用端點（例如 `<LAN-IP>:1235` 的 `gufo-27b`，按需啟動；或另設端點），而不是改回 `provider: main` 或其他 provider。本機 qwen3vl-2b（1935）已於 2026-12-20 退役，不再作為選項。

### 關聯
- 提案：forge-20261206-014805-10aa84a6（forge-inbox，已 promote）
- 來源：hermes-agent-maintenance-handoff §2.6、§2.7、§2.1–2.2（2026-12-05）
- 壓縮常數背景（0.75 地板、14 區段模板、threshold_tokens 語意）：見 `operating-style.md` R5

---

## Runes 專用 PostgreSQL / embedding（2026-12-13 校正）

Status: active

| 項目 | 現值 |
|---|---|
| Service / container | `runes-memory-postgres` |
| Image | `pgvector/pgvector:1.0.0-pg18-trixie` |
| PostgreSQL | 18.7 |
| pgvector | 1.0.0（2026-12-13 升級） |
| DB / user | `runes_memory` / `runes` |
| Host port | `127.0.0.1:5433` |
| Volume | `runes-memory-pgdata`；PG18+ 掛 `/var/lib/postgresql`，不是舊的 `/data` |
| Embedding | `llama-vk-m3`（`bge-m3`，1024 維）@ `127.0.0.1:1934` |
| Schema | `chunks.embedding vector(1024)`；migration `003_embedding_dim_1024.sql` |
| 入庫 | 49 documents / 371 chunks；371/371 embedded（2026-12-13） |

- 這是 Runes 的**檢索索引 DB**；canonical 內容仍在 git wiki，不是 DB。
- 換 embedding 模型時 `vector(N)` 必須同步；維度變更需重新 embed 所有 chunks。
- 運維：`bin/hermes-memory-migrate` → `tools/importer/importer.py` → `bin/hermes-memory-smoke`；smoke 的 M10/M20.4 fixture SKIP 不是 failure。
- 舊 `hermes-memory-postgres` / `hermes_memory` 已淘汰，勿再使用。

---

## Docker 服務版本（2026-12-27 校正）

| 服務 | 現行版本 | 備註 |
|---|---|---|
| SearXNG (`hermes-searxng`) | **2026.12.26-34c191342** | `/search` JSON 27 results；contact_url/limiter 已補；ahmia/torch disabled |
| Redis (`firecrawl-redis-1`) | **8.12.2** | Firecrawl cache/queue；PING/PONG 正常 |
| OpenViking (`openviking`) | **v0.6.0** | Hermes plugin/bridge 3.0.7（catalog pin 3.0.2）；MCP 18 tools；`vlm=gufo-35b`；`max_concurrent=2`、`max_tokens=131072`；idle extraction 開啟；default built-in |
| llama.cpp (`llama-vk-m3`) | **b13719** | 僅 bge-m3；`--parallel 4`；embedding 1024 維；Qwen3-VL 2B（1935）已退役 |
| Runes Postgres (`runes-memory-postgres`) | **pgvector 1.0.0 / PG 18** | extension 已 `ALTER EXTENSION`；371 chunks / 1024 dim；無 vector index |
| Firecrawl (`firecrawl-api-1` 等) | **v2 image build 2026-12-22** | Playwright build 2026-12-15；v1 API 已停止；Hermes 使用 `/v2/*` |

### 本機 web 路由

- `secretary` / `researcher` / `opencode-researcher` / `writer` / `builder` / `aeon-builder`：優先 local SearXNG（`127.0.0.1:8088`）+ Firecrawl（`127.0.0.1:3002`），允許 fallback 但回覆必須標 `search_source`。
- `coordinator` / `runes-holder`：web plugins 與 web toolset **硬關閉**，不自行瀏覽。
- Firecrawl v2 self-hosted 的 `storeInCache`/`maxAge` 相容性 patch 在 Hermes provider；`hermes update` 後需由 `hermes-upgrade-verify` 重測。
