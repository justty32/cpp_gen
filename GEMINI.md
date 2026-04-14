# GEMINI 專案上下文：C++ 程式碼生成器 (Config-Driven)

## 專案狀態
本專案已完成核心架構的建立，目前具備完整的「監控 -> 分析 -> 生成 -> 提交」自動化流水線。
- **最新進展 (2026-04-14)**: 已實作批量處理 (Batch Mode)、自動生成單元測試 (GTest Integration) 及 AI 協作導引功能。

## 核心設計原則 (AI-Friendly & Human-Friendly)
1.  **模板說明書 (Manifest Driver)**: 人類在 `templates/manifest.yaml` 中用自然語言描述模板用途，AI 則根據此描述自動選擇正確的工具。這使得系統對於 AI 和人類來說都是自解釋的。
2.  **Git 序列化 (Git Serialization)**: 每次變動都自動產生 Git commit。這不僅是備份，也是給 AI 系統的一個「確認點」，方便 AI 追蹤自己的修改歷史。
3.  **高度抽象 (Config Abstraction)**: 所有行為 (模型選擇、監控路徑、模板存放) 都放在 `config.yaml`，確保代碼邏輯與配置解耦。
4.  **三階代碼架構**: 
    - `src/generated`: AI 全自動生成的沙盒區。
    - `src/manual`: 用戶手動維護的邏輯。
    - `src/collaboration`: 使用 `cog` 進行 AI 與人類共同維護的協作區。

## 技術棧詳解
- **ECS 核心 (EnTT)**: 使用 `entt::registry` 作為資料存儲核心，所有生成的系統與組件皆遵循 EnTT 的 API 規範。
- **監控系統 (Watchdog)**: 支援熱重載，能偵測 `config.yaml` 的變動並自動更新內部狀態。
- **AI 整合 (LiteLLM)**: 使用 Jinja2 渲染動態 Prompt，將現有模板列表自動注入 AI 的上下文。
- **生成引擎 (Jinja2)**: 支援結構化代碼生成，輸出穩定的 C++ boilerplate。
- **回退機制 (GitManager)**: 整合 Git 指令，支援自動提交與生成後的版本管理。
- **原地更新 (Cog)**: 整合 `cogapp` 實作在 C++ 註解中執行 Python 腳本來更新程式碼。

## 開發者指南 (AI & Human)
- **新增模式**:
  - `python main.py watch`: 啟動實時監控。
  - `python main.py batch`: 一次性同步所有定義。
  - `python main.py collab --file <path>`: 針對協作區檔案請求 AI 導引。
  - `python main.py undo`: 撤銷最後一次 AI 生成的 commit。
- **新增模板**: 
  1. 在 `templates/` 目錄下建立 `.jinja2` 檔案。
  2. 在 `templates/manifest.yaml` 中加入模板名稱、描述及必要欄位。
- **調整 AI 行為**: 直接修改 `prompts/ecs_component.txt` 或能力的 `system_prompt.txt`。
- **日誌追蹤**: 所有事件皆有結構化前綴 (如 `[AI_TASK]`, `[SUCCESS]`)，方便監控與除錯。
