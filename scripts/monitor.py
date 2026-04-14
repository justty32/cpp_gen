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

# 設定基礎日誌，這對 AI 追蹤非常重要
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

    def on_created(self, event):
        self._handle_event(event, "CREATED")

    def _handle_event(self, event, event_type):
        if event.is_directory:
            return
        
        # 檢查是否為設定檔變動，如果是則重載
        if os.path.abspath(event.src_path) == os.path.abspath("config.yaml"):
            logger.info(f"[CONFIG] Detected change in config.yaml. Reloading...")
            self.m.reload_config()
            return

        # 檢查副檔名
        ext = os.path.splitext(event.src_path)[1]
        if ext not in self.m.config.watch.get('extensions', []):
            return

        # Debounce: 避免短時間內重複觸發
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
        self.reload_config()
        self.observer = None

    def reload_config(self):
        """重新載入所有組件的設定"""
        try:
            self.config = Config() # 重新讀取 yaml
            # 更新 Agent 與 Generator
            self.agent = CodeGenAgent(self.config.agents[0], self.config)
            self.generator = CodeGenerator(self.config)
            logger.info("[STATUS] Configuration reloaded successfully.")
        except Exception as e:
            logger.error(f"[ERROR] Failed to reload config: {e}")

    def process_change(self, file_path):
        """核心處理流程"""
        try:
            # 1. 讀取輸入內容
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            logger.info(f"[AI_TASK] Sending {file_path} content to LLM...")

            # 2. 呼叫 AI Agent
            llm_output = self.agent.generate_code(file_path, content)
            
            # 3. 解析與生成
            instructions = self.generator.parse_llm_json(llm_output)
            if not instructions:
                logger.warning("[AI_FAIL] AI output did not contain valid JSON instructions.")
                return

            template_name = instructions.get('template_name')
            params = instructions.get('params', {})
            class_name = params.get('class_name', 'GeneratedClass')
            
            output_dir = self.config.agents[0].get('output_path', './src/generated')
            filename = f"{class_name}.hpp"
            
            # 4. 實際執行生成
            generated_code = self.generator.generate(template_name, params)
            full_path = self.generator.write_to_file(generated_code, output_dir, filename)
            logger.info(f"[SUCCESS] Code generated: {full_path}")

            # 5. Git 自動提交
            git_config = self.config.data.get('git', {})
            if git_config.get('auto_commit', True):
                msg = f"{git_config.get('commit_prefix', '[AI-GEN]')} Update {filename} based on {os.path.basename(file_path)}"
                if self.git.commit_changes(full_path, msg):
                    logger.info(f"[GIT] Changes committed. Hash: {self.git.get_last_commit_hash()[:7]}")
            
        except Exception as e:
            logger.error(f"[CRITICAL_ERROR] {str(e)}")

    def start(self):
        self.observer = Observer()
        handler = ChangeHandler(self)

        # 監控 config.yaml 本身
        self.observer.schedule(handler, ".", recursive=False)

        # 監控目標資料夾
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
