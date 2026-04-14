import os
import json
import re
from jinja2 import Environment, FileSystemLoader, select_autoescape
from .config_loader import Config

class CodeGenerator:
    def __init__(self, global_config: Config):
        self.config = global_config
        self.template_dir = self.config.data.get('agents', [{}])[0].get('templates_dir', './templates')
        
        # 初始化 Jinja2 環境
        self.env = Environment(
            loader=FileSystemLoader(self.template_dir),
            autoescape=select_autoescape()
        )
        
        # 載入模板清單以進行名稱映射
        self.manifest = self._load_manifest()

    def _load_manifest(self):
        import yaml
        manifest_path = os.path.join(self.template_dir, "manifest.yaml")
        if os.path.exists(manifest_path):
            with open(manifest_path, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f)
                # 建立名稱到檔案路徑的映射
                return {t['name']: t['file'] for t in data.get('templates', [])}
        return {}

    def parse_llm_json(self, llm_output):
        """
        從 LLM 的輸出中提取 JSON 區塊。
        AI 有時會夾帶 Markdown 代碼塊，我們需要精確提取。
        """
        try:
            # 尋找 ```json ... ``` 或直接是 { ... }
            json_match = re.search(r'```json\s*(\{.*?\})\s*```', llm_output, re.DOTALL)
            if json_match:
                return json.loads(json_match.group(1))
            
            # 嘗試直接解析整個字串
            return json.loads(llm_output.strip())
        except Exception as e:
            print(f"Error parsing JSON from LLM: {e}")
            return None

    def generate(self, template_name, params):
        """
        執行渲染邏輯。
        """
        template_file = self.manifest.get(template_name)
        if not template_file:
            raise ValueError(f"Template '{template_name}' not found in manifest.")

        template = self.env.get_template(template_file)
        
        # 加入一些預設變數
        params['generator_name'] = "Gemini-CPP-Gen"
        
        return template.render(**params)

    def write_to_file(self, content, output_dir, filename):
        """
        將生成的內容寫入檔案，並嘗試執行 clang-format 排版。
        """
        import subprocess
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
            
        full_path = os.path.join(output_dir, filename)
        with open(full_path, 'w', encoding='utf-8') as f:
            f.write(content)
            
        # 嘗試自動排版 (clang-format)
        if self.config.generation.get('auto_format', False):
            clang_path = self.config.generation.get('clang_format_path', 'clang-format')
            try:
                # -i 參數表示 in-place 直接修改檔案
                subprocess.run([clang_path, "-i", full_path], check=True, capture_output=True)
                print(f"[FORMAT] Successfully formatted {full_path} with clang-format")
            except FileNotFoundError:
                print(f"[FORMAT] Warning: '{clang_path}' not found. Skipping auto-format. Please ensure clang-format is installed and in your PATH.")
            except subprocess.CalledProcessError as e:
                print(f"[FORMAT] Error formatting {full_path}: {e.stderr.decode()}")
                
        print(f"Successfully generated: {full_path}")
        return full_path

# 測試用
if __name__ == "__main__":
    from .config_loader import Config
    cfg = Config()
    gen = CodeGenerator(cfg)
    # 模擬 AI 輸出
    sample_params = {
        "class_name": "Transform",
        "fields": [{"type": "float", "name": "x"}, {"type": "float", "name": "y"}]
    }
    result = gen.generate("simple_component", sample_params)
    print("Render Result:")
    print(result)
