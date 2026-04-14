import os
import glob
import logging
from .monitor import MonitorSystem
from .config_loader import Config

logger = logging.getLogger("BatchGen")

class BatchGenerator:
    def __init__(self, config_path="config.yaml"):
        self.config = Config() # 這裡會自動讀取預設路徑
        self.monitor = MonitorSystem()
        
    def run(self):
        logger.info("[BATCH] Starting batch generation for all definitions and collaboration files...")
        
        # 1. 取得所有定義檔 (.json, .yaml)
        definition_dirs = self.config.watch.get('target_dirs', [])
        extensions = self.config.watch.get('extensions', ['.json', '.yaml', '.hpp', '.cpp'])
        
        target_files = []
        for d in definition_dirs:
            for ext in extensions:
                pattern = os.path.join(d, f"*{ext}")
                files = glob.glob(pattern)
                target_files.extend(files)
        
        if not target_files:
            logger.info("[BATCH] No files found to process.")
            return

        logger.info(f"[BATCH] Found {len(target_files)} files to process.")
        
        # 2. 依序執行處理流程
        for file_path in target_files:
            logger.info(f"[BATCH] Processing: {file_path}")
            self.monitor.process_change(file_path)
            
        logger.info("[BATCH] Batch generation completed.")

if __name__ == "__main__":
    # 簡單測試
    logging.basicConfig(level=logging.INFO)
    gen = BatchGenerator()
    gen.run()
