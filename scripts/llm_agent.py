import os
from litellm import completion
from .config_loader import Config
from .capability_manager import CapabilityManager

class CodeGenAgent:
    def __init__(self, global_config: Config):
        self.global_config = global_config
        self.model = self.global_config.llm.get('model', 'gemini/gemini-1.5-pro-latest')
        self.temperature = self.global_config.llm.get('temperature', 0.1)
        
        # 使用能力管理器整合所有掛載的提示詞
        self.cap_manager = CapabilityManager(self.global_config.data)
        self.system_prompt = self.cap_manager.get_aggregated_system_prompt()

        # 自動生成測試的額外指令
        if self.global_config.generation.get('generate_tests', False):
            self.system_prompt += "\n\n### 額外要求 (IMPORTANT):\n"
            self.system_prompt += "由於專案開啟了 `generate_tests` 功能，你必須針對生成的組件或系統，額外生成一個單元測試任務。\n"
            self.system_prompt += "請返回一個 JSON 數組 (List)，其中包含主代碼生成任務與測試生成任務。\n"
            self.system_prompt += "測試任務應使用 `gtest_example` 模板。\n"
            self.system_prompt += "\n範例多任務輸出:\n"
            self.system_prompt += "```json\n"
            self.system_prompt += "[\n"
            self.system_prompt += "  {\n"
            self.system_prompt += "    \"template_name\": \"simple_component\",\n"
            self.system_prompt += "    \"params\": { \"class_name\": \"Position\", \"fields\": [...] }\n"
            self.system_prompt += "  },\n"
            self.system_prompt += "  {\n"
            self.system_prompt += "    \"template_name\": \"gtest_example\",\n"
            self.system_prompt += "    \"params\": { \"target_class\": \"Position\", \"target_header\": \"Position.hpp\", \"is_system\": false }\n"
            self.system_prompt += "  }\n"
            self.system_prompt += "]\n"
            self.system_prompt += "```\n"

    def suggest_cog_update(self, collab_file_path, collab_content, related_definitions=""):
        """
        針對協作區檔案，建議如何編寫 cog 區塊來同步定義。
        """
        user_message = f"Collaboration File: {collab_file_path}\n"
        user_message += f"Current Content:\n{collab_content}\n\n"
        if related_definitions:
            user_message += f"Related Definitions:\n{related_definitions}\n\n"
        
        user_message += "Please suggest a Python `cog` block (within /* [[[cog ... ]]] */) to automate updates in this file."

        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": user_message}
        ]

        try:
            print(f"Calling LLM for collaboration suggestion in {collab_file_path}...")
            response = completion(
                model=self.model,
                messages=messages,
                temperature=0.3
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"/* LLM_SUGGEST_ERROR: {str(e)} */"

    def generate_code(self, changed_file_path, file_content):
        """
        根據變動的檔案內容，呼叫 LLM 生成程式碼。
        為了讓 AI 更好操作，我們強制要求輸出特定格式 (例如純 JSON 或純代碼塊)。
        """
        user_message = f"File changed: {changed_file_path}\n\nContent:\n{file_content}\n\nPlease generate the corresponding C++ code."

        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": user_message}
        ]

        try:
            print(f"Calling LLM ({self.model}) for {changed_file_path}...")
            response = completion(
                model=self.model,
                messages=messages,
                temperature=self.temperature,
                max_tokens=self.global_config.llm.get('max_tokens', 4000)
            )
            # 提取生成的文本
            generated_text = response.choices[0].message.content
            return generated_text
        except Exception as e:
            print(f"Error calling LLM: {e}")
            # 這裡的錯誤訊息設計得更結構化，方便未來的 AI 代理除錯
            return f"/* LLM_GENERATION_ERROR: {str(e)} */"

# 測試用
if __name__ == "__main__":
    from .config_loader import Config
    config = Config()
    if config.agents:
        agent = CodeGenAgent(config.agents[0], config)
        print("Agent initialized successfully.")
