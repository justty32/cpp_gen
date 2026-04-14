import time
import os
import sys
import logging
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from .config_loader import Config
from .llm_agent import CodeGenAgent
from .generator import CodeGenerator
from .git_utils import GitManager
from .state_manager import StateManager

# 設定基礎日誌
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    datefmt='%H:%M:%S'
)
logger = logging.getLogger("CPPGenMonitor")

class ChangeHandler(FileSystemEventHandler):
    def __init__(self, monitor_instance):
        self.m = monitor_instance
        self.last_triggered = {}
        self.debounce = self.m.config.watch.get('debounce_seconds', 1.5)

    def on_modified(self, event):
        self._handle_event(event, "MODIFIED")

    def on_deleted(self, event):
        if event.is_directory:
            return
        logger.info(f"[DELETED] Definition removed: {event.src_path}")
        self.m.handle_deletion(event.src_path)

    def _handle_event(self, event, event_type):
        if event.is_directory:
            return
        
        if os.path.abspath(event.src_path) == os.path.abspath("config.yaml"):
            logger.info(f"[CONFIG] Detected change in config.yaml. Reloading...")
            self.m.reload_config()
            return

        ext = os.path.splitext(event.src_path)[1]
        if ext not in self.m.config.watch.get('extensions', []):
            return

        now = time.time()
        if event.src_path in self.last_triggered:
            if now - self.last_triggered[event.src_path] < self.debounce:
                return
        self.last_triggered[event.src_path] = now

        logger.info(f"[{event_type}] Detected: {event.src_path}")
        self.m.process_change(event.src_path)

class MonitorSystem:
    def __init__(self):
        self.config = Config()
        self.git = GitManager()
        self.state = StateManager(self.config.data.get('paths', {}).get('state_file', '.gen_state.json'))
        self.reload_config()
        self.observer = None

    def reload_config(self):
        """重新載入所有組件的設定"""
        try:
            self.config = Config()
            self.agent = CodeGenAgent(self.config)
            self.generator = CodeGenerator(self.config)
            self.state = StateManager(self.config.data.get('paths', {}).get('state_file', '.gen_state.json'))
            logger.info("[STATUS] Configuration reloaded successfully.")
        except Exception as e:
            logger.error(f"[ERROR] Failed to reload config: {e}")

    def handle_deletion(self, file_path):
        """處理定義檔被刪除的情況：同步刪除生成的代碼"""
        try:
            base_name = os.path.splitext(os.path.basename(file_path))[0]
            output_dir = self.config.data.get('paths', {}).get('sandbox', './src/generated')
            
            target_file = os.path.join(output_dir, f"{base_name}.hpp")
            
            if os.path.exists(target_file):
                logger.info(f"[SYNC] Removing generated code for deleted definition: {target_file}")
                os.remove(target_file)
                
                git_config = self.config.data.get('git', {})
                if git_config.get('auto_commit', True):
                    msg = f"{git_config.get('commit_prefix', '[AI-GEN]')} Remove {base_name}.hpp as its definition was deleted"
                    self.git._run_command(["git", "add", target_file])
                    self.git._run_command(["git", "commit", "-m", msg])
                    logger.info(f"[GIT] Deletion committed.")
            
            # 同時從狀態紀錄中移除
            if file_path in self.state.data:
                del self.state.data[file_path]
                self.state.save_state()

        except Exception as e:
            logger.error(f"[ERROR] Failed to sync deletion: {e}")

    def process_change(self, file_path):
        """核心處理流程"""
        try:
            # 判斷變動路徑
            normalized_path = file_path.replace("\\", "/")
            is_collab = "collaboration" in normalized_path
            
            if is_collab:
                # 協作區：執行 cog 原地更新，保留用戶手寫部分
                logger.info(f"[COLLAB] Detected change in collaboration zone: {file_path}. Running cog...")
                from .cog_runner import CogRunner
                runner = CogRunner(self.config)
                runner._run_cog_on_file(file_path)
                return

            # 沙盒區 (definitions 變動)：執行增量生成
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # 增量檢查
            current_checksum = self.state.generate_checksum(content, self.agent.system_prompt)
            if self.config.data.get('generation', {}).get('incremental', True):
                if not self.state.is_changed(file_path, current_checksum):
                    logger.info(f"[SKIP] No changes in definition or prompt for {file_path}. Skipping.")
                    return

            logger.info(f"[AI_TASK] Changes detected. Sending {file_path} to LLM...")

            # 呼叫 AI Agent
            llm_output = self.agent.generate_code(file_path, content)
            
            # 解析與生成
            all_instructions = self.generator.parse_llm_json(llm_output)
            if not all_instructions:
                logger.warning("[AI_FAIL] AI output did not contain valid JSON instructions.")
                return

            generated_files = []
            for instructions in all_instructions:
                template_name = instructions.get('template_name')
                params = instructions.get('params', {})
                
                # 決定檔名：組件類別名 或 系統名，若是測試則加上 _test
                class_name = params.get('class_name') or params.get('system_name') or params.get('target_class', 'GeneratedClass')
                
                if template_name == "gtest_example":
                    filename = f"{class_name}_test.cpp"
                else:
                    filename = f"{class_name}.hpp"
                
                output_dir = self.config.data.get('paths', {}).get('sandbox', './src/generated')
                
                generated_code = self.generator.generate(template_name, params)
                full_path = self.generator.write_to_file(generated_code, output_dir, filename)
                generated_files.append(full_path)
            
            # 更新狀態雜湊
            self.state.update_checksum(file_path, current_checksum)
            logger.info(f"[SUCCESS] {len(generated_files)} files generated and state updated.")

            # Git 自動提交
            git_config = self.config.data.get('git', {})
            if git_config.get('auto_commit', True) and generated_files:
                msg = f"{git_config.get('commit_prefix', '[AI-GEN]')} Update {os.path.basename(file_path)} (generated {len(generated_files)} files)"
                # 將所有變動檔案一次性提交
                for f in generated_files:
                    self.git._run_command(["git", "add", f])
                self.git._run_command(["git", "commit", "-m", msg])
                logger.info(f"[GIT] Changes committed.")
            
        except Exception as e:
            logger.error(f"[CRITICAL_ERROR] {str(e)}")

    def start(self):
        self.observer = Observer()
        handler = ChangeHandler(self)

        self.observer.schedule(handler, ".", recursive=False)

        for target_dir in self.config.watch.get('target_dirs', []):
            if os.path.exists(target_dir):
                self.observer.schedule(handler, target_dir, recursive=False)
                logger.info(f"[WATCH] Monitoring: {target_dir}")
            else:
                logger.warning(f"[WATCH] Path not found: {target_dir}")

        self.observer.start()
        logger.info("[SYSTEM] Monitor is running. Use Ctrl+C to exit.")
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            self.observer.stop()
            logger.info("[SYSTEM] Monitor stopped.")
        self.observer.join()

def main():
    monitor = MonitorSystem()
    monitor.start()

if __name__ == "__main__":
    main()
