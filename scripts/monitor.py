import time
import os
import sys
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from .config_loader import Config
from .llm_agent import CodeGenAgent
from .generator import CodeGenerator
from .git_utils import GitManager

class ChangeHandler(FileSystemEventHandler):
    def __init__(self, config: Config, agent: CodeGenAgent, generator: CodeGenerator, git: GitManager):
        self.config = config
        self.agent = agent
        self.generator = generator
        self.git = git
        self.last_triggered = 0
        self.debounce = config.watch.get('debounce_seconds', 1.5)

    def on_modified(self, event):
        if event.is_directory:
            return
        
        # 檢查副檔名
        ext = os.path.splitext(event.src_path)[1]
        if ext not in self.config.watch.get('extensions', []):
            return

        # Debounce
        current_time = time.time()
        if current_time - self.last_triggered < self.debounce:
            return
        self.last_triggered = current_time

        print(f"\n[Detected Change] {event.src_path}")
        self._process_change(event.src_path)

    def _process_change(self, file_path):
        try:
            # 讀取檔案內容
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # 呼叫 AI Agent
            llm_output = self.agent.generate_code(file_path, content)
            
            # 解析 JSON
            instructions = self.generator.parse_llm_json(llm_output)
            if not instructions:
                print("Failed to parse AI output. No code generated.")
                return

            # 生成代碼
            template_name = instructions.get('template_name')
            params = instructions.get('params', {})
            class_name = params.get('class_name', 'GeneratedClass')
            
            # 決定輸出路徑
            output_dir = self.config.agents[0].get('output_path', './src/generated')
            filename = f"{class_name}.hpp"
            
            generated_code = self.generator.generate(template_name, params)
            full_path = self.generator.write_to_file(generated_code, output_dir, filename)

            # Git 保存機制
            git_config = self.config.data.get('git', {})
            if git_config.get('auto_commit', True):
                msg = f"{git_config.get('commit_prefix', '[AI-GEN]')} Update {filename} based on {os.path.basename(file_path)}"
                success = self.git.commit_changes(full_path, msg)
                if success and git_config.get('remind_user'):
                    print(f"Code committed to git. Hash: {self.git.get_last_commit_hash()[:7]}")
            elif git_config.get('remind_user'):
                print(f"Generation complete! Please remember to review and commit: {full_path}")

        except Exception as e:
            print(f"Error processing change: {e}")

def main():
    config = Config()
    git = GitManager()
    agent = CodeGenAgent(config.agents[0], config)
    generator = CodeGenerator(config)

    handler = ChangeHandler(config, agent, generator, git)
    observer = Observer()

    # 監控所有目標資料夾
    for target_dir in config.watch.get('target_dirs', []):
        if os.path.exists(target_dir):
            observer.schedule(handler, target_dir, recursive=False)
            print(f"Watching: {target_dir}")
        else:
            print(f"Warning: Watch directory {target_dir} not found.")

    observer.start()
    print("Monitor started. Press Ctrl+C to stop.")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()

if __name__ == "__main__":
    main()
