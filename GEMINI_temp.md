# GEMINI 臨時任務快照 (2026-04-14)

## 當前進度
- **三階代碼架構**: 已完成 `src/generated` (沙盒)、`src/manual` (手冊)、`src/collaboration` (協作) 三個區域的自動處理邏輯。
- **能力包掛載**: 已支援遞迴發現 `capabilities/` 下所有嵌套資料夾的 `manifest.yaml`。
- **增量生成**: 透過 `.gen_state.json` 的 SHA256 雜湊值檢查，避免重複調用 LLM。
- **Git 保存與回退**: `python main.py undo` 已實作，可撤銷帶有 `[AI-GEN]` 標籤的最後一次提交。
- **EnTT 整合**: Prompt 與模板已深度適配 EnTT 庫慣用法。

## 核心組件路徑
- 進入點: `main.py`
- 核心引擎: `scripts/monitor.py`, `scripts/capability_manager.py`
- 狀態紀錄: `.gen_state.json`
- 測試定義: `definitions/SpaceCombat.json`
- 協作範例: `src/collaboration/BattleCore.hpp`

## 下一步計畫 (待辦)
- [x] **批量處理模式**: 實作 `python main.py batch` 以一次性同步所有定義。 (Done: `scripts/batch_gen.py`)
- [x] **自動生成測試**: 在 `config.yaml` 中開啟 `generate_tests` 並實作對應的 Prompt 規則。 (Done: Updated `llm_agent.py` and `monitor.py` to support multi-task generation)
- [x] **協作區 Prompt 導引**: 讓 AI 能主動感知 `src/collaboration/` 的檔案內容並推薦 `cog` 更新方案。 (Done: `python main.py collab --file <path>`)
- [x] **安裝環境依賴**: 在執行環境中執行 `pip install -r requirements.txt` (尤其是 `cogapp`) 以啟用原地更新。 (Done: Installed `cogapp`)

## AI 接手注意事項
- 系統已啟動熱重載，修改 `config.yaml` 或 `capabilities/` 下的 `manifest.yaml` 會即時生效。
- 所有的日誌皆帶有結構化標籤，請透過 `[SUCCESS]`, `[AI_TASK]`, `[SKIP]` 等關鍵字追蹤執行狀態。
- 專案記憶已保存「極致 AI 友善」設計原則，所有新開發的功能皆應遵循此方向。
