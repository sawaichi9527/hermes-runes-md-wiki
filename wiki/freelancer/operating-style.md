# Operating Style

Status: approved

## 繁體中文輸出政策（zh-Hant Output Policy）

### Scope
所有面向使用者的輸出（Lark 回覆、報告、簡報、交付物）均須為繁體中文（zh-Hant）。

### 規則
1. writer profile 產出必須用繁中。
2. secretary 是唯一使用者交付閘門：送出前跑 zh_check.py。
3. zh_check FAIL → 先改寫为繁中，不得直接交付。
4. 技術名詞、commands、paths、API names、error messages、model names 保留原文（非翻譯對象）。

### 關聯
- 實作：secretary SOUL 語言政策 + 交付檢查鍊
- 經驗卡：OV（Plur→OpenViking migration；OV 是 episodic layer，Runes 才是 canonical）
- 閘門機制：kanban-dispatch §8 繁中閘門

## Hermes-Agent 操作規則（v0.23.6 R1–R6）

Status: approved（2026-12-06 自 forge-inbox 提案 elevate；提案 forge-20261206-014805-d0431040）

### Scope
跨 profile 適用的 hermes-agent 操作規則，源自 2026-12-05 hermes-agent v0.23.6（commit `a6d60eda2aa6`）六項維護修正之實測歸納。屬 context／evidence（D22 — user 是最終裁判），非最終真相；尚未跨版本複驗，hermes 升級後應按各規則註記重核（尤其 R1 的 VALID_STATUSES 與 R5 的常數）。

### 規則

**R1 — kanban 終止只用 `archived`，不要發明狀態。**
- `tasks.status` 合法值來自 `hermes_cli/kanban_workflow.py`（`DEFAULT_STATUSES = {triage, todo, scheduled, ready, running, blocked, review, done} | {archived}`）；不在清單裡的狀態會靜默落進看板 Todo 欄。
- `archived` 是保留狀態、預設被看板隱藏、可逆（`archived → triage/todo/ready`）、且在 `VALID_STATUSES` 內；`Workflow.can_move` 對 `dst == ARCHIVED` 直接允許（唯一無條件轉移）。
- 判準：「這張卡不會再動了」→ 用 `archived` + 事件寫原因，不新增狀態。

**R2 — 擴充功能不要住進核心；用外部腳本 + 公開 CLI + 唯讀 DB。**
- 範例：外部 janitor `~/.hermes/janitors/kanban_abandoned.py`——讀 DB 唯讀（`file:...?mode=ro`）、動作走公開 CLI（`hermes kanban comment` / `hermes kanban archive`）、置於 git checkout 之外 → `hermes update` 零衝突、停用只需關 timer。
- 判準：想加自動化，先問「能不能用 CLI 完成？」能就不要改核心；真的非改不可，把改動壓到最小並留測試。

**R3 — 任何本地修改都會被 `hermes update` 的 stash/restore 處理，產生靜默 bug。**
- update 遇 local changes 會 `stash → checkout 新 commit → apply`；上游若也改同一處，會疊成重複程式碼，不報錯（實測：`reclaimed.append(tid)` 重複、計數 ×2）。
- 判準：每次 `hermes update` 後必跑 `git status` + `git diff`，特別檢查「同一行出現兩次」；長期而言本地補丁應逐步移到外部（R2）。

**R4 — 設定檔 vs 程式碼 vs 主模型的生效語意不同。**

| 類型 | 生效方式 |
|---|---|
| `config.yaml`（含 `auxiliary.*`） | 每次呼叫讀取，以檔案 mtime 失效快取 → 改完即生效 |
| Python 程式碼 | 程序記憶體內 → 必須 `hermes gateway restart` |
| 主模型（agent 建立時綁定） | 新 session 才生效；既有 session 保留舊模型 |

註：`_worker_config_snapshot()` 只影響 safe worker（子代理沙箱），不影響 gateway 主程序。

**R5 — 壓縮相關的三個固定事實。**
1. 小於 512K 的視窗有 0.75 地板（raise-only）：`_SMALL_CTX_WINDOW_LIMIT = 512_000`、`_SMALL_CTX_THRESHOLD_PERCENT = 0.75`；256K 視窗 → 196,608 tokens。官方文件兩處舊敘述「262,144 × 0.50 = 131,072」與程式碼不符，以程式碼為準；引用官方文件前按當前版本再核對。
2. 摘要模板有 14 個區段（`_summary_template_sections`，含 `Errors & Fixes`、`Critical Context`、lean session log、`Pruned Skills`）；不要用硬編子集覆寫（事故：本地補丁硬編 8 個標題，漏掉 `Errors & Fixes`／`Critical Context`）。
3. `threshold_tokens` 只在需要絕對上限時設定；設了就變成「比例與此值取低者」，會讓壓縮提早發生（事故：`threshold_tokens: 32000` 配合已移除的 32K compactor，導致壓縮比建議值早約 6 倍觸發）。

**R6 — 換主模型時，cron 任務的 model 釘選不會跟著換。**
- cron job 可被 `--model` / `--pin` 釘在特定模型（user-owned），此時 profile 的 `model.default` 對它完全無效。
- 排查：`grep -n '"model"' ~/.hermes/profiles/*/cron/jobs.json`（找釘選）；`HERMES_HOME=~/.hermes/profiles/<profile> hermes cron list`。
- 修正：`HERMES_HOME=~/.hermes/profiles/<profile> hermes cron edit <job_id> --unpin`——`--unpin` 清掉 model 與 provider，任務改為跟隨 `cron.model` → 主模型。注意 `hermes cron edit` 預設操作 default profile，必須用 `HERMES_HOME` 指到目標 profile，否則回 "Job not found"。
- 相關陷阱：`custom_providers` 條目也帶 `model:` 欄位，只在「session 明確選用該具名 provider」時生效，不影響主模型路由，但會讓 grep 結果看起來很嚇人。

### 關聯
- 來源：hermes-agent-maintenance-handoff §3（2026-12-05 維護修正交接文件）
- 提案：forge-20261206-014805-d0431040（forge-inbox，已 promote）
- 平台工具集陷阱與壓縮路由最終狀態：見 `services.md`
- 元件位置（janitor/systemd/備份）：見 `local-environment.md`
