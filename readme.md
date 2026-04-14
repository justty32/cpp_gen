# C++ 程式碼生成器 (LLM & ECS 導向)

本專案是一個智慧化、設定驅動的 C++ 程式碼生成工具，結合了 **LiteLLM (AI)** 與 **Jinja2 (模板)**。它能自動監控檔案變動，並根據變動意圖自動生成高品質的 C++ 原始碼，特別針對遊戲開發中的 ECS 架構進行優化。

## 核心功能
- 🚀 **持續監控模式 (Watch Mode)**：即時監測 `definitions/` 檔案變動並觸發生成。
- 📦 **批量處理模式 (Batch Mode)**：一次性處理專案中所有的定義檔，實現全同步。
- 🧪 **自動生成測試 (Auto Testing)**：在生成 C++ 原始碼的同時，自動生成基於 Google Test 的單元測試。
- 🤝 **AI 協作導引 (Collab Mode)**：針對用戶手寫代碼提供 AI 導航與 `cog` 自動化區塊更新方案。
- 🤖 **AI 智慧生成**：透過 LiteLLM 接入 Gemini-2.0-Flash，根據自然語言或簡單 JSON 生成複雜代碼。
- 🛠️ **可擴充模板系統**：人類可輕易在 `manifest.yaml` 定義新模板，AI 會自動學習如何調用。
- 💾 **Git 自動保存**：生成後自動提交 Git commit，確保每一版代碼皆可回退。
- ⚙️ **高度可配置**：一切邏輯皆由 `config.yaml` 驅動，敏感資訊存放於 `.env`。

## 快速開始
1.  **安裝依賴**：
    ```bash
    pip install -r requirements.txt
    ```
2.  **配置環境**：
    - 將 `.env.example` 複製為 `.env` 並填入 `GEMINI_API_KEY`。
3.  **模式選擇**：
    - **監控模式**: `python main.py watch`
    - **批量模式**: `python main.py batch`
    - **協作導引**: `python main.py collab --file src/collaboration/BattleCore.hpp`
    - **回退上一次生成**: `python main.py undo`
4.  **觸發生成**：
    在 `definitions/` 資料夾下建立一個名為 `MoveSystem.json` 的檔案，描述您的需求。

## 專案結構
- `scripts/`: 核心 Python 邏輯 (監控、AI、生成、Git)。
- `templates/`: Jinja2 模板與說明書 (`manifest.yaml`)。
- `prompts/`: AI 的「腦袋」設定。
- `definitions/`: 使用者的輸入源 (監控對象)。
- `src/generated/`: 自動生成的 C++ 檔案輸出地。
