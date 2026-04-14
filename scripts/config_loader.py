import yaml
import os
from dotenv import load_dotenv

class Config:
    def __init__(self, config_path="config.yaml"):
        # 載入環境變數
        load_dotenv()
        
        # 讀取 YAML 設定
        with open(config_path, 'r', encoding='utf-8') as f:
            self.data = yaml.safe_load(f)
            
        # 快捷屬性
        self.watch = self.data.get('watch', {})
        self.llm = self.data.get('llm', {})
        self.agents = self.data.get('agents', [])
        self.generation = self.data.get('generation', {})

    def get_api_key(self, key_name="GEMINI_API_KEY"):
        return os.getenv(key_name)

# 測試用
if __name__ == "__main__":
    config = Config()
    print(f"Watch directories: {config.watch.get('target_dirs')}")
    print(f"Default model: {config.llm.get('model')}")
