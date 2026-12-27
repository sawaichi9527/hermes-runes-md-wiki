# Local Environment

Status: seed

## Purpose

Non-secret local environment notes for this workspace.

## Safety

Do not store passwords, API keys, tokens, private keys, database credentials, or raw sensitive logs.

---

## 現況（2026-12-27 校正）

> 以下為現行架構；下方「v0.23.6 維護產物」保留為歷史記錄。

| 項目 | 現值 |
|---|---|
| Hermes | v1.1.1（`4f19896848cf`） |
| 主模型 | `gufo-35b` @ LiteLLM `http://<LAN-IP>:1235/v1` |
| Context | `524288` |
| Gufo 35b | 6 sessions × 524,288；上游 `max_output=131072`（Hermes v1.1.1 不送 client output cap）；MTP；reasoning low |
| Gufo 27b | 1 × 262,144；**按需**，不隨 `service up` 啟動 |
| OpenViking | v0.6.0；Hermes plugin/bridge 3.0.7；8 named profiles；default built-in；MCP 18 tools；`vlm=gufo-35b`、`max_concurrent=2`、`max_tokens=131072`；idle extraction 開啟 |
| llama-embed | bge-m3 b13719（1934）；Qwen3-VL 2B（1935）與模型檔已於 2026-12-20 退役 |
| 基本 slot | S1 secretary、S2 coordinator、S3–S4 leaf（上限 2） |
| 溢出 slot | S5–S6：例外／4 slot 滿載時的原生壓縮 |
| Kanban | `max_in_progress=3`；leaf `per_profile=2`；coordinator/secretary 1；`children=1`；tick 30 |
| max_tokens | legacy `agent.max_tokens` 已移除（Hermes 不讀）；上游 gufo-35b `max_output=131072`；監測改看 `finish_reason='length'` |
| 壓縮 | `threshold=0.75`；executor 寫死 4（不可主動控制） |
| Cron | secretary 5 active（91d、watchdog、max_tokens、Digest Push、Auto expiry 3d）＋ default/global no-agent watchdog；舊 filter／fallback digest paused 退役 |

**記憶體**：35b 6×512K 峰值 77.1 GiB GTT；+27b 常駐 105.6 GiB、MemAvail 4.1 GiB → 27b 不常駐。

**OpenViking**：v0.6.0；plugin/bridge 3.0.7 的 Node bridge 與 MCP 已補齊，automatic context + idle extraction 已開啟；default profile 維持 built-in。OV 0.6.0 移除 `/search/recall` 等舊 API；plugin 3.0.7 使用 `/search/search` + `mode=context`。Hermes plugin catalog 仍 pin 3.0.2，暫勿執行 plugin update。


---

## 元件位置（v0.23.6 維護產物，2026-12-05）

Status: approved（2026-12-06 自 forge-inbox 提案 elevate；提案 forge-20261206-014805-10aa84a6）

| 元件 | 路徑 | 說明 |
|---|---|---|
| 外部 janitor | `~/.hermes/janitors/kanban_abandoned.py` | 755；乾跑預設，`--apply` 才動作 |
| janitor 文件 | `~/.hermes/janitors/README.md` | 設計理由／判死條件／用法 |
| systemd service | `~/.config/systemd/user/kanban-abandoned.service` | `--apply --hours 24` |
| systemd timer | `~/.config/systemd/user/kanban-abandoned.timer` | 每 6 小時，`Persistent=true` |
| 已還原的補丁 | `~/.hermes/patches/local-modifications-20261205/` | `context_compressor.patch`、`kanban_db_dispatch.patch`（可 `git apply` 回歸） |
| DB 快照 | `~/.hermes/kanban.db.bak-20261205` | 遷移前 |
| 設定備份 | `~/.hermes/config.yaml.bak-20261205-{compression,threshold,qwen4}` | 三次修改各一份 |
| profile 備份 | `~/.hermes/profiles/*/config.yaml.bak-20261205-qwen4` | 6 份 |

janitor 判死條件（全部成立才歸檔）：`status IN ('blocked','unknown')` + `current_run_id IS NULL` + `claim_lock`／`worker_pid` 為空 + `last_heartbeat_at` 超過 `--hours` + 近 `--hours` 無任何 `task_events`／`task_comments`。預設 24 小時；歸檔前會留 comment 說明原因，並保留 `archived` 事件與 run outcome。

### 關聯
- 提案：forge-20261206-014805-10aa84a6（forge-inbox，已 promote）
- 來源：hermes-agent-maintenance-handoff §4（2026-12-05）
- 規則背景（R2 外部腳本模式、R1 archived 狀態）：見 `operating-style.md`
