# 專案執行紀錄與決策歷史 (Hot Memory)

本文件僅記錄專案的「熱記憶 (Hot Memory)」，包含專案滾動式摘要 (Rolling Summary) 以及最近 3~5 筆重大變更的索引摘要。
詳細的歷史變更日誌與細節已物理分離至 [[plan/cold-history.log]]，供 Agent 使用 `grep_search` 等工具檢索，免除 RAG 複雜度，且杜絕 HTML 註記標籤遭毀損的風險。

---

## 📌 專案滾動式摘要 (Rolling Summary)

- **當前核心目標**：搭建具備漸進式揭露、跨平台自動探索、安全性防禦與極簡化架構的 AI 專案模板 (`agent-project-template`)。
- **當前系統架構關鍵決策**：
  - 採用 **v2 跨平台標準架構**：根目錄 [[AGENTS.md]]（≤ 140 行 Tier 1 憲法）、`.agents/skills/`（對齊 `agentskills.io`，移除 `.gitignore` 忽略）、[[docs/]]（`specs/`、`architecture/`、`adr/`）與範本專用 [[docs/migration/v1-to-v2-guide.md]]。
  - 導入 **「雙軌版本模式 (Dual Versioning Strategy)」**：模式 A (SemVer 2.0: `vMAJOR.MINOR.PATCH` + Conventional Commits + Gitflow) 與 模式 B (CalVer: `vYYYY.MM.DD` / `v1.0.YYYYMMDD.Z`)。
  - 新增獨立 [[scripts/version_engine.py]] 模組採用策略模式解耦腳本邏輯。
  - 更新 [[scripts/bootstrap.py]] 落實 **未選定機制清理規範 (Cleanup Rule)**、雙軌條件標記切割，並於複製 `docs/` 時排除 `migration/`。
  - 升級開工協定為 **「兩階段漸進式啟動 (Two-Stage Bootstrap Protocol)」**，並確立「新專案初始化守則 (Agent Lazy Prompt 詢問)」。
  - 搬移冷歷史日誌至 [[plan/cold-history.log]]，讓 [[logs/]] 恢復為純選用暫存目錄。
  - 導入 **「單一寫入者原則 (Single Writer Rule)」** 限制 Sub-Agent 寫入權限，並實施 **「三維客觀 DoD 矩陣」**（Type A Markdown 檔名大小寫、內嵌 JSON/YAML/Mermaid 語法、`[[Wiki Link]]` 存在性且無違規內部 `file:///` 連結）。
  - Git Commit 規範修訂：Header 強制規範 (Conventional Commits / CalVer 前綴)，Body 不限制/允許使用中文說明 (Permitted CJK, not forced)。

---

## ⚡ 最近變更索引 (Recent Change Indexes - Last 3~5 Entries)

### v1.0.5 Release v1.0.5: cross-platform v2 layout, tracked SSOT, 4-stage sync, and hardened hooks
- **變更項目**：
  * Adopt cross-platform v2 layout (root AGENTS.md, .agents/skills/, docs/specs|architecture|adr) and template-only v1-to-v2 migration guide.
  * Replace ignored .sync-state.json with Git-tracked project-meta.json SSOT and fix CalVerStrategy.bump (v1.0.YYYYMMDD.Z).
  * Implement pure-stdlib 4-stage scripts/sync_project.py (--check, --dry-run, --bump) and harden commit-msg + pre-commit hooks.
  * Exclude scripts/bootstrap.py and __pycache__ from bootstrapped targets and document field-tested migration pitfalls.

### [2026-12-31] SlaveSim FB-001 ~ FB-006 工具鏈與遷移指南強化
- **變更項目**：
  * 版控 SSOT 轉正：以受版控 `project-meta.json` 取代 `.sync-state.json`，修復 [[scripts/version_engine.py]] `CalVerStrategy.bump` 格式為 `1.0.YYYYMMDD.Z`，並統一 [[scripts/bootstrap.py]] 產出結構化 Append-at-Bottom [[plan/cold-history.log]]。
  * 實作 [[scripts/sync_project.py]] 4 階段管線（純標準庫＋可選 PyYAML），支援 `--check` Type A 靜態門禁、`--dry-run`、選用 `--bump` 與冪等 `PROCESS.md` / `MEMORY.md` 滾動索引同步。
  * 加固 [[scripts/git_hook_validator.py]]（`#` 註解過濾、原生 Merge/Revert 放行、`!` 支援、`>72` warning-only）並於 [[scripts/install_hooks.py]] 安裝跨平台 `pre-commit` + `commit-msg`；[[scripts/bootstrap.py]] 複製時排除自身並消除 `__pycache__`。
  * 補齊 [[docs/migration/v1-to-v2-guide.md]] 實戰地雷（`.agents/` 清理與 `git status --ignored`、目錄深度 `+1` `../` 連結、`bootstrap.py` / `sync_project.py` 先 diff 再合併、`project-meta.json` 與 `cold-history.log` 排序檢查）。

### [2026-12-30] refactor(template): adopt v2 cross-platform layout (AGENTS.md, .agents/skills, docs/)
- **變更項目**：
  * 將原置於 `plan/` 的規範檔瘦身重整並搬移至根目錄 [[AGENTS.md]]（Tier 1 憲法＋路由表，含 `@KEEP:TEMPLATE` 包裹初始化守則）。
  * 將原 `skills/` 搬移至 `.agents/skills/`，移除 `.gitignore` 對 `.agents/` 的忽略並新增個人覆寫忽略項；`.agents/skills/council/SKILL.md` 移除非標準 `triggers:` 鍵，`.agents/skills/README.md` 對齊 `agentskills.io` 標準。
  * 將原 `doc/` 與 `structure/` 整併至 [[docs/specs/]] 與 [[docs/architecture/]]（收錄 Supervisor/DataPool 選用參考），新增 [[docs/adr/adr-template.md]] 與範本專用 [[docs/migration/v1-to-v2-guide.md]]。
  * 更新 [[scripts/bootstrap.py]] 對應新路徑並排除 `docs/migration`，同步更新 [[README.md]] 與 [[plan/]] 各指引文件及章節參照。

### v1.0.3 feat(bootstrap): dual versioning cleanup and agent guardrails
- **變更項目**：
  * 實作未選定機制清理規範 (Cleanup Rule)，於 [[plan/GIT-GUIDE.md]]、[[AGENTS.md]] 及 [[README.md]] 植入條件標記。
  * 重寫 [[scripts/bootstrap.py]] 實作條件標記渲染，徹底切割雙軌版本與專案說明的殘留。
  * 更新 [[README.md]] 新增 Agent 專用惰性啟動提示詞 (Lazy Prompt)。
  * 強化 Agent 新專案啟動護欄，強制於執行 bootstrap 前向使用者確認設定。
  * 確立 `main` 分支必須使用附註標籤 (Annotated Tag) 撰寫發布重點，與 `develop` 必須強制快進同步 (`--ff-only`) 的雙主線紀律。

### v1.0.0 feat(template): upgrade template to v2.0 Production Edition with Skill Library and Dual Versioning
- **變更項目**：
  * 全面升級 AI 專案模板至 v2.0 Production Edition。
  * 建立技能庫架構（現 `.agents/skills/`），將 Council 徹底 Skill 化（`.agents/skills/council/SKILL.md`）。
  * 實作雙軌版本模式 (SemVer 2.0 vs CalVer) 與 [[scripts/version_engine.py]] 策略模式引擎。
  * 搬移 cold-history.log 至 [[plan/cold-history.log]]，讓 [[logs/]] 恢復為純選用目錄。
  * 綜觀全局復原 [[README.md]] (造車公司比喻、目錄決策樹、Option A/B 啟動、Agent 一指 Prompt)。
  * 嚴格禁止專案內部使用 file:/// 絕對路徑，全面強制採用 Obsidian Wiki Link。
  * 升級 [[scripts/sync_project.py]] 與 [[scripts/git_hook_validator.py]] 靜態品質檢驗關卡。
  * 實作兩階段 Bootstrapping、Single Writer Rule 與 Git Author 簽名檢查。
