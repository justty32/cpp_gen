import subprocess
import os
import glob
import sys
from .config_loader import Config

class CogRunner:
    """
    對 python 'cogapp' 的簡單封裝，用於掃描專案目錄並執行原地程式碼更新。
    這允許開發者在 C++ 註解中寫入 Python 腳本來呼叫 AI 或直接生成。
    """
    def __init__(self, config: Config = None):
        self.config = config or Config()
        
    def process_all(self):
        # 尋找可能含有 cog 標籤的目標路徑
        target_dirs = self.config.watch.get('target_dirs', ['./src'])
        extensions = ['.cpp', '.hpp', '.h']
        
        target_files = []
        for d in target_dirs:
            for ext in extensions:
                # 這裡使用簡單的 glob，未來可視需求改寫為深度遞迴
                search_pattern = os.path.join(d, '**', f'*{ext}')
                files = glob.glob(search_pattern, recursive=True)
                target_files.extend(files)

        if not target_files:
            print("No C++ files found in target directories to process with cog.")
            return

        print(f"Found {len(target_files)} potential C++ files. Running cog...")
        
        # 呼叫 cog
        for file in target_files:
            self._run_cog_on_file(file)

    def _run_cog_on_file(self, filepath):
        try:
            # 使用 python -m cogapp 確保在各個環境都能被呼叫
            # -r 參數代表 "replace" (原地取代)
            # -z 參數代表移除不必要的 EOF 字元
            result = subprocess.run(
                [sys.executable, "-m", "cogapp", "-r", "-z", filepath], 
                capture_output=True, 
                text=True
            )
            
            # 檢查輸出看是否有變更或錯誤
            if result.returncode != 0:
                print(f"[COG ERROR] in {filepath}:\n{result.stderr}")
            elif "Warning" in result.stderr:
                 print(f"[COG WARNING] in {filepath}:\n{result.stderr}")
            elif result.stdout.strip():
                 print(f"[COG] Processed {filepath}")
                 
        except FileNotFoundError:
            print("Error: 'cog' command not found. Have you installed 'cogapp'? (pip install cogapp)")
        except Exception as e:
            print(f"[COG FAILED] for {filepath}: {e}")

if __name__ == "__main__":
    runner = CogRunner()
    runner.process_all()
