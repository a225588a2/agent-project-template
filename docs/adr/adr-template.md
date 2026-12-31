<!-- [TEMPLATE ELEMENT / 模板要素] -->
> **說明**：本檔案為 AI 專案模板之架構決策紀錄範本 (`adr-template.md`)。當觸發 T3 重大架構決策並達成共識後，請複製本範本建立實作檔案 `docs/adr/0001-<kebab-case-title>.md`（流水號遞增）。

# ADR-XXXX：`<決策標題，例如：採用 YAML 作為結構化規格唯一真理來源>`

| 欄位 | 內容 |
| :--- | :--- |
| **狀態 (Status)** | `Proposed` \| `Accepted` \| `Deprecated` \| `Superseded by ADR-YYYY` |
| **日期 (Date)** | `YYYY-MM-DD` |
| **決策者 (Deciders)** | `[例如：專案負責人 / Council 議會]` |
| **關聯 T3 議會 / Issue** | `[例如：#12 或 logs/archived/<topic-slug>/]` |

---

## 1. 背景與問題 (Context)

> [說明：描述促使此決策發生的技術背景、業務約束、現行架構痛點與非功能性需求。僅陳述客觀事實與限制，不預設立場。]

---

## 2. 決策結論 (Decision)

> [說明：以明確、可執行的主動語態陳述最終採納的方案（例如：「我們決定採用……，並將……隔離至……」）。]

---

## 3. 評估方案比較 (Considered Options)

> [說明：列出討論過程中所評估的候選方案，包含最終未被採納的方案及其取捨理由。]

| 方案 | 優點 (Pros) | 缺點 / 風險 (Cons) | 結論 |
| :--- | :--- | :--- | :--- |
| **方案 A：`[名稱]`** | `[優點]` | `[缺點]` | `Adopted / Rejected` |
| **方案 B：`[名稱]`** | `[優點]` | `[缺點]` | `Adopted / Rejected` |

---

## 4. 影響與權衡 (Consequences)

- **正面影響 (Positive)**：`[例如：消除資料不同步風險、降低新進成員理解成本]`
- **負面影響 / 代價 (Negative)**：`[例如：增加建置前驗證步驟、初期學習曲線]`
- **風險緩解措施 (Mitigation)**：`[針對上述負面影響或風險的具體防禦與補償機制]`

---

## 5. 驗證與後續行動 (Verification & Follow-up)

- [ ] `[驗證此決策正確性的 DoD 測試、靜態檢查或里程碑指標]`
- [ ] `[需同步更新的檔案，例如 [[docs/architecture/]]、[[docs/specs/]] 或 [[plan/PROCESS.md]]]`
