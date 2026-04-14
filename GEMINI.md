# GEMINI 專案上下文：C++ 程式碼生成器 (Config-Driven)

## 專案概述
本專案是一個具備 LLM 智慧與監控功能的 **C++ 程式碼生成器**。其核心設計原則是 **「一切皆可配置」**，透過外部設定檔與環境變數實現高度靈活性。

## 架構組件

### 1. 設定管理 (Configuration)
- **`config.yaml`**: 儲存所有非敏感的邏輯設定，包括監控路徑、LLM 參數、Agent 規則等。
- **`.env`**: 儲存 API Keys (如 `GEMINI_API_KEY`) 等敏感資訊。
- **Prompts**: AI Agent 的提示詞存放於獨立檔案中，便於微調。

### 2. 監控與觸發 (Monitor)
- 利用 `watchdog` 監聽檔案變動。
- 變動事件會根據 `config.yaml` 的規則映射到特定的 AI Agent。

### 3. AI Agent (LiteLLM)
- 統一透過 `litellm` 調用 LLM。
- Agent 負責理解變動意圖，並決定生成的程式碼內容。

### 4. 生成引擎 (Generator)
- **cog**: 用於在現有 C++ 檔案中進行原地更新。
- **Jinja2**: 用於根據結構化數據生成全新的類別或標頭檔。

## 開發規範
- **分離原則**: 
    - 不要將 API Key 硬編碼。
    - 不要將具體的 Prompt 內容寫在 Python 代碼中。
    - 所有的路徑變數應優先從 `config.yaml` 讀取。
- **安全性**: `.env` 檔案必須被 Git 忽略。

## 預計資料夾結構
```text
cpp_gen/
├── config.yaml          # 全域設定
├── .env                 # 敏感資訊 (不進 Git)
├── prompts/             # AI 提示詞
├── templates/           # Jinja2 模板
├── scripts/             # Python 核心邏輯
└── definitions/         # 使用者定義的資料 (監控目標)
```
