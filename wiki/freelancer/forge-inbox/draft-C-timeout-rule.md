---
status: draft
quality: agent-drafted
created: 2026-09-11
proposer: secretary
approved: false
---

## 分派任務給 profile agent 的 timeout 規則

Metadata:
- domain: workflow
- source: native memory entry (secretary profile)

Summary:
因走本地有限算力模型服務（<LOCAL_LLM_HOST>:1234/v1），terminal 調 coordinator 等 wrapper 的 timeout 必須延長（default 300s 夠用，太長被截斷會回傳不全）。

健康檢查：exit_code 0 + 完整回傳即正常。
