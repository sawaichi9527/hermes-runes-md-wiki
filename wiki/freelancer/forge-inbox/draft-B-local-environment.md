---
status: draft
quality: agent-drafted
created: 2026-09-11
proposer: secretary
approved: false
---

## 本地環境與保護路徑

Metadata:
- domain: infra
- source: native memory entry (secretary profile)

Summary:
workspace/daily 是「定向情報推送」cron 工作目錄（state.json 每分鐘讀寫；.py 腳本非 cron 引用，可 archive 到 _Archieve/）。本地推理後端 http://<LOCAL_LLM_HOST>:1234/v1 = native compiled llama.cpp OpenAI server。

Protected:
- /home/eye/workspace/hermes-runes-md-wiki（OPC Runes 治理核心 git repo，勿刪）

Note:
- ornith-1.5-35b-a3b 為 reasoning model，max_tokens<~20 會回傳空內容，用 ≥64。
