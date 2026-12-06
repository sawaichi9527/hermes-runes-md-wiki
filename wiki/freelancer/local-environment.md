# Local Environment

Status: seed

## Purpose

Non-secret local environment notes for this workspace.

## Safety

Do not store passwords, API keys, tokens, private keys, database credentials, or raw sensitive logs.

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
