# Agent 工作與執行規範 (AGENTS.md)

> [!IMPORTANT]
> **🌟 最高指導原則 (Supreme Directive)：「先思考，再提問討論，再執行」**
> 執行任何非瑣碎或涉及架構/結構變更的操作前，必須先思考影響；若需求或範疇有疑慮，應先與使用者提問對齊後再執行。

---

## §0. 會話啟動協定 (Two-Stage Bootstrap)

1. **Stage 1（熱記憶載入）**：優先讀取 [[plan/MEMORY.md]]，掌握滾動摘要與最近變更。
2. **Stage 2（邊界、護欄與技能掃描）**：掃描 [[plan/TARGET.md]] 的 `Scope of Work` 與本文件 `§5` 行為護欄。支援 Agent Skills 標準的平台會自動探索 `.agents/skills/`；若環境不支援自動探索，請手動掃描 `.agents/skills/*/SKILL.md` 的 YAML Frontmatter。
3. **Stage 3（按需載入）**：處理具體任務時，再按需讀取 [[plan/PROCESS.md]]、[[plan/GIT-GUIDE.md]]、[[docs/specs/]]、[[docs/architecture/]] 或 [[docs/adr/]]。

<!-- @KEEP:SEMVER -->
> 讀取完畢後回報：「我已掌握專案現況，目前處於 [階段 X]，本專案版本策略為 SemVer 2.0，準備執行 [簡述下一步]。」
<!-- @END:SEMVER -->
<!-- @KEEP:CALVER -->
> 讀取完畢後回報：「我已掌握專案現況，目前處於 [階段 X]，本專案版本策略為 CalVer，準備執行 [簡述下一步]。」
<!-- @END:CALVER -->

<!-- @KEEP:TEMPLATE -->
### 新專案初始化守則（範本專用）
- 從本範本建立新專案前，**必須先與使用者確認**：(1) 版本策略（SemVer 2.0 或 CalVer）、(2) 專案名稱 (`--name`)、(3) 選用目錄 (`--modules`，參照 [[README.md]])。
- **禁止**使用 `--non-interactive` 跳過確認；確認後執行 [[scripts/bootstrap.py]]。
<!-- @END:TEMPLATE -->

---

## §1. 目錄導覽與命名規範

| 路徑 | 定位 | 載入時機 |
| :--- | :--- | :--- |
| [[AGENTS.md]] | Tier 1 全域憲法與路由表 | 每次啟動必讀 |
| `.agents/skills/` | 跨平台技能庫（工具自動探索隱藏目錄） | 按需觸發載入 |
| [[plan/]] | 專案目標、進度、記憶、Git 指南、回饋與冷日誌 | Stage 1–3 |
| [[docs/specs/]] | 功能、資料 Schema、排除規則與 SSoT 規格 | 按需載入 |
| [[docs/architecture/]] | 模組地圖、時序/流程圖與架構模式參考 | 按需載入 |
| [[docs/adr/]] | 架構決策紀錄 (Architecture Decision Records) | 按需載入 |
| 選用目錄 | `source/`、`test/`、`scripts/`、`logs/`、`refer/` | 依專案啟用 |

- **命名規範**：計畫與根憲法採 `UPPER-CASE`（`AGENTS.md`、`plan/*.md`）；一般文件與技能目錄採 `kebab-case`（`docs/**/*.md`、`.agents/skills/<skill-name>/SKILL.md`）；程式依語言慣例（Python 強制 `snake_case`）。
- **Obsidian `[[Wiki Link]]` 鐵律**：專案內部引用一律使用 `[[Wiki Link]]`，**嚴禁使用內部 `file:///` 連結**（`file:///` 僅允許指向本機專案外部資源作為最後避難手段）。人類閱讀文件集中於可見的 `plan/` 與 `docs/`；`.agents/` 專供 Agent 工具探索。

---

## §2. 模組拆分原則 (SRP)

- 依 **SRP 單一職責原則** 拆分模組，單檔 **1,200 行** 為軟性警示；超過時應重構並同步更新 [[docs/architecture/]]。
- 重大架構選型或不可逆變更，須於 [[docs/adr/]] 建立 ADR 紀錄（範本見 [[docs/adr/adr-template.md]]）。

---

## §3. 決策分級與 Sub-Agent 單一寫入者原則

| 級別 | 定義 | Agent 行為與流程 |
| :--- | :--- | :--- |
| **T1 自主決定** | 輕微改動、排版或命名修正 | 直接執行，紀錄至 [[plan/cold-history.log]]。 |
| **T2 知會即可** | 常規功能微調、測試與參數優化 | 執行後主動簡報告知使用者。 |
| **T3 必須討論** | 核心架構變更、Schema 修改、重大重構 | 暫停並啟動 `.agents/skills/council/SKILL.md` 討論，決議後於 [[docs/adr/]] 記錄 ADR。 |

- **單一寫入者原則 (Single Writer Rule)**：調度子代理限 `max_depth = 1`、`max_children = 2`。Sub-Agent **僅具唯讀權限，或僅能寫入 `.council/` 暫存檔**；嚴禁 Sub-Agent 呼叫 [[scripts/sync_project.py]] 或寫入 [[plan/MEMORY.md]] / [[plan/cold-history.log]]，統一由 Parent Agent 單線寫入。

---

## §4. 版本控制與 DoD 摘要

詳細 Git 流程與分支操作見 [[plan/GIT-GUIDE.md]]。`project-meta.json` 為版控 SSOT，`plan/cold-history.log` 採由舊到新檔尾追加 `[YYYY/MM/DD vX.Y.Z] Summary` 格式。
<!-- @KEEP:SEMVER -->
- **SemVer 2.0**：版號 `vMAJOR.MINOR.PATCH`；Header 嚴格符合 Conventional Commits 正則 (`type(scope): summary`)；Body 允許中文。`main` 發布須用附註標籤 (`git tag -a vX.X.X -m "..."`)，且 `--no-ff` 合併後須立即 `develop` 快進 (`--ff-only`) 至 `main`。
<!-- @END:SEMVER -->
<!-- @KEEP:CALVER -->
- **CalVer**：版號 `vX.Y.YYYYMMDD.Z`（預設 `v1.0.YYYYMMDD.Z`）；Header 嚴格符合 CalVer 前綴正則；Body 允許中文。
<!-- @END:CALVER -->
- **Hook 自我糾錯**：變更後執行 [[scripts/sync_project.py]]；若 Git Hook 攔截，最多 2 次自我修正，否則以 `WIP --no-verify` 暫存並請求人工介入。
- **三維 DoD 矩陣**：(1) **Type C** 代碼變更須 100% 單元測試綠燈；(2) **Type A** 文件變更須通過 [[scripts/sync_project.py]] 檢查（檔名規範 `plan/` UPPER-CASE 與 `docs/` kebab-case、內嵌 JSON 與選用 PyYAML 語法、`[[Wiki Link]]` 存在性，且**無違規內部 `file:///` 連結**）；(3) **狀態同步**完成 [[plan/PROCESS.md]] 與 [[plan/MEMORY.md]] 更新。

---

## §5. 行為邊界護欄與忽略清單

- **✅ 總是執行 (Always Do)**：開工執行 Two-Stage Bootstrap；編輯前貫徹「先讀後寫」；完成後執行 [[scripts/sync_project.py]]。
- **⚠️ 先詢問再行動 (Ask First)**：涉及 T3 架構/Schema 變更、引入新套件、機敏憑證或刪除核心目錄。
- **🚫 絕不執行 (Never Do)**：嚴禁硬編碼 API Key/密碼/憑證；嚴禁外洩 `.env` 或機敏設定；嚴禁未確認之破壞性指令（如 `rm -rf /`、`git reset --hard`）；嚴禁自動執行 `git push origin --delete` 或 `git branch -D`（`git branch -d` 失敗即停止回報）。
- **忽略清單**：`.git`, `.obsidian`, `.vscode`, `.idea`, `.venv`, `.pytest_cache`, `logs/archived`, `.council`。
