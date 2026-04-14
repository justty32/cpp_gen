# C++ 程式碼生成器 (LLM & ECS 導向)

本專案旨在建立一個現代化、智慧化的 C++ 程式碼生成器，結合了傳統的模板技術與最新的 LLM (大語言模型) 能力，特別針對遊戲開發中的 **ECS (Entity Component System)** 架構進行優化。

## 核心目標
- **自動化 boilerplate**: 消除手寫 ECS 組件與系統註冊的繁瑣工作。
- **智慧化感知**: 透過 LLM 理解高階意圖，自動生成複雜的 C++ 邏輯。
- **即時回饋**: 檔案變動即觸發生成，實現「所改即所得」的開發體驗。

## 核心技術
- **生成引擎**:
    - [cog](https://nedbatchelder.com/code/cog/): 嵌入式 Python 程式碼生成。
    - [Jinja2](https://jinja.palletsprojects.com/): 強大的 C++ 程式碼模板化。
- **AI 整合**:
    - [LiteLLM](https://github.com/BerriAI/litellm): 統一的 LLM API 呼叫框架，支援多種模型。
- **自動化運作**:
    - [watchdog](https://github.com/gorakhargosh/watchdog): 監控資料夾變動。

## 預計功能
1.  **持續監控模式 (Watch Mode)**: 
    - 啟動後持續掃描 `definitions/` 或 `src/` 資料夾。
    - 偵測到檔案變動時，自動觸發 AI Agent 進行分析。
2.  **LLM 整合生成**:
    - 利用 AI Agent 自動補全 ECS 組件的序列化、反射以及系統邏輯。
    - 支援透過註解 (Annotations) 導引 AI 生成特定程式碼區塊。
3.  **多模型支援**:
    - 透過 LiteLLM，開發者可以自由切換 Gemini, GPT-4, 或 Claude 進行程式碼生成。

## 安裝與準備 (開發中)
```bash
# 安裝基礎套件
pip install cogapp jinja2 litellm watchdog python-dotenv
```

## 使用場景範例
1.  在 `player.json` 中定義一個新屬性。
2.  監控模式偵測到變動。
3.  AI Agent 呼叫 Gemini API 根據 `player.json` 生成對應的 C++ `Component` 結構。
4.  `cog` 自動更新 `PlayerComponents.hpp`。

---
*本專案目前處於規劃與初期開發階段。*
