# Skill 庫架構規範 (Agent Skills Specification)

本目錄 (`.agents/skills/`) 為專案的 **跨平台技能庫與專業 SOP 車間**，對齊 `agentskills.io` 開放標準，可被 **Antigravity (AGY)、Codex、Cursor、GitHub Copilot、Claude Code、Gemini CLI** 等主流 AI 工具自動探索與載入。

---

## 📁 結構與命名規範 (Directory & File Structure)

每個 Skill 獨立存放於 `.agents/skills/` 下的 `kebab-case` 子目錄，並以 **`SKILL.md`** 作為主要指引檔案：

```text
.agents/skills/
├── README.md               # 本規範文件
├── council/                # 討論議會與多 Agent 協作 Skill
│   └── SKILL.md            # Council 技能核心指引 (YAML Frontmatter + Markdown)
└── <skill-name>/           # 其他專屬技能目錄 (kebab-case)
    ├── SKILL.md            # 技能主要規範 (必要)
    ├── scripts/            # (可選) 可執行輔助腳本
    ├── references/         # (可選) 輔助參考文件或範本
    └── assets/             # (可選) 靜態資源、範本或圖表
```

---

## 📝 SKILL.md 格式規範 (Format Specification)

每個 `SKILL.md` **必須** 以標準的 **YAML Frontmatter** 開頭（僅包含 `name` 與 `description` 核心欄位，不使用非標準 `triggers:` 鍵），隨後接 Markdown 指引與作業 SOP。

### 格式範例：

```markdown
---
name: skill-name
description: >-
  簡短說明本 Skill 的職責與明確觸發情境（例如：當面臨 T3 重大決策、架構變更或特定工作流時啟用），
  讓支援平台在漸進式揭露階段即可準確匹配。
---

# Skill 標題 (Markdown 指引開始)

## 核心理念與適用情境
...

## 執行步驟與 SOP
...
```

### 關鍵欄位說明：
- **`name`**：Skill 的唯一識別名稱（與子目錄名一致，使用 `kebab-case`）。
- **`description`**：精簡清楚地描述職責與適用/觸發情境，供各平台進行語意匹配與自動喚醒。

---

## 🔄 漸進式揭露與發現機制 (Progressive Disclosure & Discovery)

1. **啟動索引（低 Token 成本）**：支援 `agentskills.io` 的平台會自動探索 `.agents/skills/*/SKILL.md`，啟動階段僅讀取 `name` 與 `description`（不支援自動探索的環境可於 Stage 2 手動掃描）。
2. **按需載入（On-Demand Loading）**：
   - 當任務匹配 `description` 情境（例如面臨 **T3 重大決策**）時，才完整讀取對應 `.agents/skills/council/SKILL.md` 與其 `references/`、`scripts/`。
