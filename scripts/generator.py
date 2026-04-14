import os
import json
import re
from jinja2 import Environment, FileSystemLoader, select_autoescape
from .config_loader import Config

from .capability_manager import CapabilityManager
from jinja2 import Environment, FileSystemLoader, select_autoescape, BaseLoader, TemplateNotFound

class CapabilityLoader(BaseLoader):
    """
    自定義的 Jinja2 Loader，支援從 CapabilityManager 的多個路徑讀取模板。
    """
    def __init__(self, cap_manager: CapabilityManager):
        self.cap_manager = cap_manager

    def get_source(self, environment, template):
        # 這裡的 template 是模板名稱，例如 simple_component
        path = self.cap_manager.find_template(template)
        if not path or not os.path.exists(path):
            raise TemplateNotFound(template)
        
        mtime = os.path.getmtime(path)
        with open(path, 'r', encoding='utf-8') as f:
            source = f.read()
        return source, path, lambda: mtime == os.path.getmtime(path)

class CodeGenerator:
    def __init__(self, global_config: Config):
        self.config = global_config
        self.cap_manager = CapabilityManager(self.config.data)
        
        # 初始化 Jinja2 環境，使用自定義的 CapabilityLoader
        self.env = Environment(
            loader=CapabilityLoader(self.cap_manager),
            autoescape=select_autoescape()
        )

    def parse_llm_json(self, llm_output):
        """
        從 LLM 的輸出中提取 JSON 區塊。
        AI 有時會夾帶 Markdown 代碼塊，我們需要精確提取。
        """
        try:
            # 尋找 ```json ... ``` 或直接是 { ... }
            # 支援 [ ... ] (數組) 或 { ... } (單一對象)
            json_match = re.search(r'```json\s*([\[\{].*?[\]\}])\s*```', llm_output, re.DOTALL)
            raw_json = json_match.group(1) if json_match else llm_output.strip()
            
            data = json.loads(raw_json)
            
            # 強制將其標準化為 List[dict] 格式
            if isinstance(data, dict):
                return [data]
            elif isinstance(data, list):
                return data
            return None
        except Exception as e:
            print(f"Error parsing JSON from LLM: {e}")
            return None

    def generate(self, template_name, params):
        """
        執行渲染邏輯。
        """
        # 這裡直接使用 template_name，因為我們的 CapabilityLoader 會根據名稱去尋找
        template = self.env.get_template(template_name)
        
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
