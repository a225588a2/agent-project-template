# v1 → v2 跨平台架構遷移指南 (Migration Guide)

> **範本專用文件 (Template-Only)**：本指南協助已採用舊版 `agent-project-template` (v1) 結構的既有專案，無痛升級至 v2 跨平台標準架構。執行 `scripts/bootstrap.py` 建立全新專案時，本檔案不會被複製至新專案中。

---

## 1. 改版背景與核心收益 (Why v2?)

v1 結構將 Agent 規範放在 `plan/AGENT.md`、技能放在 `skills/`，並將規格與藍圖分散在 `doc/` 與 `structure/`。v2 架構進行了以下關鍵演進：

1. **跨平台原生自動探索 (Zero-Config Discovery)**：
   - 根目錄 `AGENTS.md` 與 `.agents/skills/` 已成為 **Antigravity (AGY 1.6.3+)、OpenAI Codex、Cursor、GitHub Copilot、Claude Code、Gemini CLI** 等主流 AI 工具的共通標準。
   - 移除 `.gitignore` 對 `.agents/` 的封鎖並納入版控後，任何團隊成員或 CI 工具開箱即可自動探索技能庫，不再需要手動提示「去讀 `plan/AGENT.md` 和 `skills/`」。
2. **漸進式揭露與 Token 成本優化 (Progressive Disclosure)**：
   - 根目錄 `AGENTS.md` 精簡為 **Tier 1 憲法與路由表（≤ 140 行 / < 10 KB）**，專案特定架構範例下沉至 `docs/architecture/`。
   - `.agents/skills/*/SKILL.md` 採用標準 `agentskills.io` YAML Frontmatter（僅 `name` + `description`），啟動階段只載入摘要，觸發時才按需讀取全文。
3. **Obsidian 可見性與業界 `docs/` 慣例平衡**：
   - `.agents/` 作為點開頭隱藏目錄，在 Obsidian 中預設隱藏，專供 AI 工具自動探索，避免干擾人類筆記檢視。
   - 人類與 Agent 共讀文件統一收斂至可見的 `plan/` 與業界標準 `docs/`（`specs/`、`architecture/`、`adr/`），大幅降低跨工具與新成員的理解成本。

---

## 2. 前後結構對照表 (v1 → v2 Mapping Table)

| v1 舊路徑 / 項目 | v2 新路徑 / 狀態 | 遷移動作 | 說明 |
| :--- | :--- | :--- | :--- |
| `plan/AGENT.md` | `AGENTS.md` | `git mv` + 瘦身重整 | 移至根目錄作為 Tier 1 憲法（≤ 140 行），特定架構範例移至 `docs/architecture/` |
| `doc/*` | `docs/specs/*` | `git mv` + 刪除空 `doc/` | 集中功能、Schema、排除規則與 YAML SSoT 規格 |
| `structure/*` | `docs/architecture/*` | `git mv` + 刪除空 `structure/` | 集中模組地圖與時序/流程圖，新增選用架構模式參考 |
| *(無)* | `docs/adr/adr-template.md` | 新增 | T3 重大架構決策 ADR 範本 |
| `skills/council/SKILL.md` | `.agents/skills/council/SKILL.md` | `git mv` + 更新 Frontmatter | 移除非標準 `triggers:` 鍵，融入 `description`；修正 `logs/archived/` 連結 |
| `skills/README-SKILLS.md` | `.agents/skills/README.md` | `git mv` + 重寫 | 對齊 `agentskills.io` 規範與漸進式揭露說明 |
| `skills/matt-pocock-skills.md` | *(已移除)* | 刪除（可備份至 `refer/`） | 原參考已保留於範本 `refer/matt-pocock-skills.md` |
| `.gitignore`（含 `.agents/`） | `.gitignore`（移除 `.agents/`） | 編輯 | 改為追蹤 `.agents/`，僅忽略 `AGENTS.override.md`、`CLAUDE.local.md`、`.agents/*.local.*` |
| `plan/GIT-GUIDE.md`、`PROCESS.md`、`MEMORY.md`、`FEEDBACK.md`、`README.md` | 同原路徑 | 編輯更新連結 | 將舊連結改為 `[[AGENTS.md]]`、`[[docs/...]]`、`.agents/skills/...`，核對 §3/§4/§5 章節號 |
| `.sync-state.json` | `project-meta.json` | 納入版控（SSOT） | 建立僅含 `name`、`version`、`version_strategy` 之 `project-meta.json` 並移除 `.gitignore` 忽略 |
| `plan/cold-history.log` | 同原路徑 | **僅檔尾追加** | 保留既有歷史紀錄原貌不動，確認由舊到新排序，僅於尾端追加本次遷移紀錄 |

---

## 3. AI Agent 一鍵遷移提示詞 (Copy-Paste Prompt)

若希望由專案內的 AI Agent 自動完成遷移，請直接複製以下提示詞貼給 Agent：

```text
請幫我把目前這個 v1 專案遷移到 agent-project-template v2 跨平台架構（AGENTS.md + .agents/skills/ + docs/）。請嚴格遵守以下步驟與安全規範：

1. 先建立遷移專用分支（例如 chore/migrate-v2-structure），不要直接在 main 上修改，也不要執行任何破壞性 git reset。
2. 先清理殘留暫存檔再執行 `git mv` 搬移（搬移前先對 `.agents/` 與舊版 `.gitignore` 項目如 `doc/proposals` 清點暫存檔；搬移 `doc/*` -> `docs/specs/` 與 `structure/*` -> `docs/architecture/` 後注意目錄深度 `+1` 需修正 `../` 相對連結）：
   - `plan/AGENT.md` -> `AGENTS.md`
   - `doc/*` -> `docs/specs/`（搬完確認 `doc/` 已空並移除）
   - `structure/*` -> `docs/architecture/`（搬完確認 `structure/` 已空並移除）
   - `skills/council/SKILL.md` -> `.agents/skills/council/SKILL.md`
   - `skills/README-SKILLS.md` -> `.agents/skills/README.md`
   - 若有其他自訂 `skills/<name>/`，一併 `git mv` 至 `.agents/skills/<name>/`（搬完移除空 `skills/`）。
3. 瘦身 `AGENTS.md` 至 ≤ 140 行且 < 10,000 bytes：保留最高指導原則、§0 Two-Stage Bootstrap、§1 目錄導覽與 Wiki Link 鐵律、§2 SRP + 1,200 行軟性警示、§3 T1~T3 決策分級與單一寫入者原則、§4 版本/DoD 摘要、§5 行為邊界護欄與忽略清單（不可含 `.agents/`）；若有專案特定架構範例請移入 `docs/architecture/`。
4. 更新 `.gitignore` 與版控狀態 SSOT：先清點再移除 `.agents/` 與舊版忽略項目，執行 `git status --ignored` 檢查有無意外浮出之歷史檔；加入 `AGENTS.override.md`、`CLAUDE.local.md`、`.agents/*.local.*`；同時將 `.sync-state.json` 遷移為受版控之 `project-meta.json`（並移除 `.gitignore` 中的 `.sync-state.json`）。
5. 檢查 `.agents/skills/*/SKILL.md` 的 YAML Frontmatter：保留 `name` 與精簡清楚的 `description`，移除非標準 `triggers:` 鍵，並視需要更新 `.agents/skills/README.md`。
6. 建立 `docs/adr/`（需要時可參考範本建立 `adr-template.md`），並全域搜尋專案內的 `plan/AGENT.md`、`doc/`、`structure/`、`skills/`、`README-SKILLS.md` 及因目錄深度 `+1` 失效的 `../` 相對連結（改為 `../../` 或根相對 `[[Wiki Link]]`），將 `README.md`、`plan/GIT-GUIDE.md`、`plan/PROCESS.md`、`plan/MEMORY.md`、`plan/FEEDBACK.md` 及 `docs/` 內的連結與 §3/§4/§5 參照全部更新。
7. 絕對保留 `plan/cold-history.log` 既有歷史紀錄原貌不動，核對其日期為由舊到新（Append-at-Bottom），僅於檔尾追加本次遷移紀錄。
8. 嚴禁盲目覆蓋既有專案高度客製化的 `scripts/bootstrap.py`、`scripts/sync_project.py` 或自訂 CI/腳本——務必先做 diff 再挑選併入新功能，並重新執行 `python3 scripts/install_hooks.py` 更新 `pre-commit` / `commit-msg`。
9. 最後執行測試與 `python3 scripts/sync_project.py --check`（確認 `AGENTS.md` ≤ 140 行、無殘留舊路徑或斷裂 `../` 引用、所有 `[[Wiki Link]]` 皆有效、`cold-history.log` 未倒序、`project-meta.json` 已納入版控），向我回報異動摘要後再由我決定是否 commit。
```

---

## 4. 手動分步遷移指引 (Step 1–8)

### Step 1：建立備份與遷移分支
```bash
git status                  # 確認工作區乾淨
git checkout -b chore/migrate-v2-structure
```

### Step 2：清點殘留檔並以 `git mv` 搬移目錄（保留歷史）

> [!WARNING]
> **實戰地雷 1（`.agents/` 與目錄深度 `+1`）**：
> 1. 搬移至 `.agents/` 前，先清點並清理該目錄內既有本機暫存檔（避免解除 `.gitignore` 後將私密或測試暫存檔誤納入追蹤）。
> 2. `doc/*` → `docs/specs/*`、`structure/*` → `docs/architecture/*` 會使目錄深度 **+1**，搬移後既有文件中的 `../` 相對連結會全部失效（需於 Step 6 改為 `../../` 或根相對 `[[Wiki Link]]`）。

**POSIX (Linux / macOS / Git Bash)**：
```bash
mkdir -p docs/specs docs/architecture docs/adr .agents/skills
git mv plan/AGENT.md AGENTS.md
git mv doc/* docs/specs/
git mv structure/* docs/architecture/
git mv skills/council .agents/skills/council
git mv skills/README-SKILLS.md .agents/skills/README.md
# 若有其他自訂技能：git mv skills/<your-skill> .agents/skills/<your-skill>
# 若 skills/matt-pocock-skills.md 存在且已在 refer/ 保留，可用 git rm 刪除：
# git rm skills/matt-pocock-skills.md
rmdir doc structure skills 2>/dev/null || true
```

**Windows PowerShell**：
```powershell
New-Item -ItemType Directory -Force -Path docs/specs, docs/architecture, docs/adr, .agents/skills | Out-Null
git mv plan/AGENT.md AGENTS.md
Get-ChildItem doc | ForEach-Object { git mv $_.FullName docs/specs/ }
Get-ChildItem structure | ForEach-Object { git mv $_.FullName docs/architecture/ }
git mv skills/council .agents/skills/council
git mv skills/README-SKILLS.md .agents/skills/README.md
# 若有其他自訂技能請一併 git mv 至 .agents/skills/
Remove-Item doc, structure, skills -ErrorAction SilentlyContinue
```

### Step 3：瘦身重整 `AGENTS.md`
- 確認 `AGENTS.md` 維持在 **≤ 140 行** 且 **< 10,000 bytes**。
- 確認包含 §0–§5 核心區塊：
  - `§0` Two-Stage Bootstrap（說明支援平台會自動探索 `.agents/skills/`）
  - `§1` 目錄導覽與 `[[Wiki Link]]` 鐵律
  - `§2` SRP 與 1,200 行軟性警示（特定專案架構模式移入 `docs/architecture/`）
  - `§3` T1–T3 決策分級與單一寫入者原則
  - `§4` 版本控制與三維 DoD 摘要（明確禁止內部 `file:///`）
  - `§5` 行為邊界護欄與忽略清單（**移除 `.agents/`**）

### Step 4：修正 `.gitignore` 與遷移 `project-meta.json`
1. 刪除 `.agents/` 與舊版不再需要的忽略項目（如 `doc/proposals`）前，**先執行 `git status --ignored` 盤點並清理殘留暫存檔**，防止原本被忽略的歷史檔案在解除規則後意外浮出並遭誤提交。
2. 加入本機個人覆寫排除項：
```gitignore
# Agent 個人本機覆寫檔（共享之 AGENTS.md 與 .agents/ 應納入版本控制）
AGENTS.override.md
CLAUDE.local.md
.agents/*.local.*
```
3. **遷移 `.sync-state.json` → 受版控 `project-meta.json`**：
   - 從 `.gitignore` 移除 `.sync-state.json` 忽略區塊。
   - 在專案根目錄建立 `project-meta.json`（僅保留 `name`、`version`、`version_strategy` 三欄，不放 `last_updated` 等暫態雜訊），執行 `git add project-meta.json` 納入版控，並刪除本機 `.sync-state.json`。

### Step 5：更新 `.agents/skills/*/SKILL.md` Frontmatter
將每個 `SKILL.md` 的 YAML Frontmatter 精簡為標準雙欄位，把原本 `triggers:` 的關鍵字融入 `description`：
```yaml
---
name: council
description: >-
  討論議會與多 Agent 協作機制。當面臨 T3 重大決策、核心架構修改、
  資料庫 Schema 變更或重大重構時啟用。
---
```

### Step 6：全域 `grep` 排查並更新舊路徑與相對連結
使用工具搜尋全庫殘留引用與因目錄深度 `+1` 失效的相對連結：
```bash
grep -rnE "plan/AGENT\.md|\[\[doc/|\[\[structure/|\[\[skills/|README-SKILLS\.md|\.\./" \
  --exclude-dir=.git --exclude-dir=refer .
```
逐一更新以下檔案中的連結與章節參照：
- `README.md`（目錄表格與手動步驟）
- `plan/GIT-GUIDE.md`（將 `[[plan/AGENT.md]]` 改為 `[[AGENTS.md]]`，並對齊 `§3`、`§4`、`§5` 編號）
- `plan/PROCESS.md`、`plan/MEMORY.md`、`plan/FEEDBACK.md`
- `docs/specs/*`、`docs/architecture/*`、`docs/adr/*`：**檢查所有 `../` 相對路徑**（因搬移後深度 `+1`，須改為 `../../` 或統一改寫為專案根相對 `[[Wiki Link]]`），完成後執行 `python3 scripts/sync_project.py --check` 驗證連結存在性。
- **`plan/cold-history.log`**：保留既有歷史紀錄不動，**核對排序方向為由舊到新（Append-at-Bottom）**（若過去誤採由新到舊 Prepend-at-Top，`sync_project.py --check` 會報錯），僅於檔尾追加本次遷移紀錄。

### Step 7：小心合併腳本與重建 Git Hooks
> [!CAUTION]
> **實戰地雷 3（嚴禁盲目覆蓋客製化腳本）**：既有專案的 `scripts/bootstrap.py`、`scripts/sync_project.py` 或 CI 工作流常含有專案客製邏輯（如自訂檢查、特定建置參數）。**嚴禁直接整檔覆蓋**——務必先以 `diff` 比對新版範本腳本，再挑選併入所需強化（如 `project-meta.json` 讀寫、Type A 檢查、跨平台 Hook）。
- 檢查 `.github/workflows/`、Makefile、或 `scripts/` 內自訂腳本是否寫死 `doc/`、`structure/`、`skills/`、`plan/AGENT.md`。
- 若採用新版 `scripts/sync_project.py` 與 `scripts/git_hook_validator.py`，請執行 `python3 scripts/install_hooks.py` 同步安裝 `.git/hooks/pre-commit` 與 `.git/hooks/commit-msg`。

### Step 8：執行 DoD 驗證清單
- [ ] `wc -l -c AGENTS.md` 確認 ≤ 140 行且 < 10,000 bytes
- [ ] `.agents/` 與 `project-meta.json` 已納入版控，且無殘留 `.sync-state.json`；執行 `git status --ignored` 確認無意外浮出之歷史暫存檔
- [ ] 所有 `.agents/skills/*/SKILL.md` 僅含 `name` 與 `description`（無 `triggers:`）
- [ ] 排除 `refer/` 與 `plan/cold-history.log` 後，無殘留 `plan/AGENT.md`、`[[doc/`、`[[structure/`、`[[skills/`、`README-SKILLS.md` 或斷裂的 `../` 相對連結
- [ ] 核對 `plan/cold-history.log` 由舊到新排序正確，且 `python3 scripts/sync_project.py --check` 與專案單元測試全部通過

---

## 5. 常見問題與避坑指南 (FAQ & Pitfalls)

1. **Q：遷移後在 Obsidian 側邊欄看不到 `.agents/` 目錄，正常嗎？**
   - **A：完全正常且屬於預期設計。** Obsidian 預設隱藏以 `.` 開頭的資料夾，可讓人類專注閱讀 `plan/` 與 `docs/`，同時讓 AGY / Codex / Cursor 等工具自動探索 `.agents/skills/`。若偶爾需在 Obsidian 內檢視或編輯 Skill，可安裝社群外掛 *Hidden Folders Access* 或直接使用編輯器開啟。
2. **Q：團隊仍在使用僅讀取 `CLAUDE.md` 的舊版 Claude Code 工作流怎麼辦？**
   - **A**：可視需求於該專案根目錄自行建立僅 1 行的 `CLAUDE.md`，內容寫 `@AGENTS.md` 即可無縫轉發（本模板預設不強制生成，避免無謂維護負擔）。
3. **Q：Antigravity (AGY) 的條件式規則檔要放哪裡？**
   - **A**：可自行在 `.agents/rules/` 建立規則檔（`.md`）。請注意 AGY 規則檔 Frontmatter 必須使用官方支援的 `trigger:` 欄位（例如 `always_on`、`model_decision`、`glob`、`manual`），並避免使用未支援的 camelCase 鍵名。
4. **Q：為什麼不直接修改 `plan/cold-history.log` 裡的舊路徑？**
   - **A**：`cold-history.log` 是不可變的歷史審計日誌（Append-Only）。保留當時提交的真實路徑能維持歷史真確性；僅需核對其排序為由舊到新（Append-at-Bottom），並於檔尾追加一筆遷移日誌即可。
5. **Q：解除 `.gitignore` 舊規則或搬移目錄後，遇到未預期檔案浮出或 `../` 連結斷裂怎麼辦？**
   - **A**：先執行 `git status --ignored` 清點舊目錄與 `.agents/` 內的本機暫存檔再行搬移；搬入 `docs/specs/` 或 `docs/architecture/` 後因層級加深 `+1`，須將 `../` 更新為 `../../` 或改用根相對 `[[Wiki Link]]`，並以 `python3 scripts/sync_project.py --check` 全面掃描。
6. **Q：可以直接把新版 `scripts/bootstrap.py` 與 `scripts/sync_project.py` 整檔覆蓋到既有專案嗎？**
   - **A**：**千萬不要。** 若既有專案已高度客製化腳本邏輯，整檔覆蓋會直接洗掉客製功能；請先用 `diff` 比對差異，僅挑選併入新版 `project-meta.json` 與靜態檢查邏輯。
