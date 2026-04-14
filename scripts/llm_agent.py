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
