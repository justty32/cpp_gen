import os
import yaml
from jinja2 import Template

class CapabilityUnit:
    """代表一個獨立的能力單元（含有 manifest.yaml 的資料夾）"""
    def __init__(self, root_path, manifest):
        self.root_path = root_path
        self.manifest = manifest
        self.name = manifest.get('name', os.path.basename(root_path))
        self.templates = manifest.get('templates', [])
        # 計算相對路徑作為命名空間，例如 "entt_ecs/physics"
        self.namespace = manifest.get('namespace', self.name)

class CapabilityManager:
    """
    升級版：支援遞迴探索嵌套的能力包。
    它會掃描指定路徑下的所有層級，只要看到 manifest.yaml 就將其視為一個能力單元。
    """
    def __init__(self, config_data):
        self.config = config_data
        self.units = []
        self._discover_capabilities()

    def _discover_capabilities(self):
        mounted = self.config.get('mounted_capabilities', [])
        for entry in mounted:
            if not entry.get('active', True):
                continue
            
            root_search_path = entry.get('path')
            if not os.path.exists(root_search_path):
                continue

            # 遞迴掃描所有子目錄
            for root, dirs, files in os.walk(root_search_path):
                if "manifest.yaml" in files:
                    manifest_path = os.path.join(root, "manifest.yaml")
                    try:
                        with open(manifest_path, 'r', encoding='utf-8') as f:
                            manifest = yaml.safe_load(f)
                            # 建立能力單元
                            unit = CapabilityUnit(root, manifest)
                            self.units.append(unit)
                            print(f"[CORE] Discovered capability unit: {unit.name} at {root}")
                    except Exception as e:
                        print(f"[CORE] Error loading manifest at {root}: {e}")

    def get_aggregated_system_prompt(self):
        """
        聚合所有層級的 Prompt。
        深度越深的 Prompt 會排在後面，這在 LLM 中通常代表更高的優先權或更具體的指令。
        """
        full_prompt = "You are a professional C++ developer with a hierarchical toolset.\n\n"
        
        for unit in self.units:
            prompt_path = os.path.join(unit.root_path, "prompts/system_prompt.txt")
            if os.path.exists(prompt_path):
                with open(prompt_path, 'r', encoding='utf-8') as f:
                    template_content = f.read()
                    # 注入當前單元的模板資訊
                    jinja_template = Template(template_content)
                    rendered = jinja_template.render(templates=unit.templates)
                    
                    full_prompt += f"--- Capability: {unit.namespace} ---\n"
                    full_prompt += rendered
                    full_prompt += "\n\n"
        
        return full_prompt

    def find_template(self, template_name):
        """
        在所有已發現的單元中尋找模板。
        支援「短名稱」(simple_component) 或「全稱」(entt_ecs/physics/collision_body)。
        """
        for unit in self.units:
            for t in unit.templates:
                # 檢查短名稱
                if t['name'] == template_name:
                    return os.path.join(unit.root_path, "templates", t['file'])
                # 檢查命名空間全稱
                qualified_name = f"{unit.namespace}/{t['name']}"
                if qualified_name == template_name:
                    return os.path.join(unit.root_path, "templates", t['file'])
        return None

# 測試用
if __name__ == "__main__":
    from .config_loader import Config
    mgr = CapabilityManager(Config().data)
    print("\n[DEBUG] Aggregated Prompt Preview:")
    print(mgr.get_aggregated_system_prompt()[:500] + "...")
