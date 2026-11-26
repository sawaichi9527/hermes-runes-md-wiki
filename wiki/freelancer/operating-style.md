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
- 經驗卡：PLUR-MIG-14（plur→OV）
- 閘門機制：kanban-dispatch §8 繁中閘門
