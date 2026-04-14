import os
import yaml
from jinja2 import Template
from litellm import completion
from .config_loader import Config

class CodeGenAgent:
    def __init__(self, agent_config, global_config: Config):
        self.agent_config = agent_config
        self.global_config = global_config
        self.model = self.global_config.llm.get('model', 'gemini/gemini-1.5-pro-latest')
        self.temperature = self.global_config.llm.get('temperature', 0.2)
        
        # 載入模板清單
        self.template_manifest = self._load_template_manifest()
        
        # 載入並渲染 System Prompt
        self.system_prompt = self._render_system_prompt(self.agent_config.get('prompt_file'))

    def _load_template_manifest(self):
        manifest_path = "templates/manifest.yaml"
        if os.path.exists(manifest_path):
            with open(manifest_path, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f).get('templates', [])
        return []

    def _render_system_prompt(self, prompt_path):
        if not prompt_path or not os.path.exists(prompt_path):
            return "You are an expert C++ developer."
            
        with open(prompt_path, 'r', encoding='utf-8') as f:
            template_str = f.read()
            
        # 使用 Jinja2 將模板清單注入 Prompt
        jinja_template = Template(template_str)
        return jinja_template.render(templates=self.template_manifest)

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
