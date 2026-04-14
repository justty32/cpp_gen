import argparse
import sys
from scripts.monitor import MonitorSystem
from scripts.config_loader import Config
from scripts.batch_gen import BatchGenerator
from scripts.cog_runner import CogRunner

from scripts.git_utils import GitManager

def main():
    parser = argparse.ArgumentParser(description="Gemini C++ Code Generator (POC)")
    parser.add_argument("mode", choices=["watch", "batch", "cog", "undo", "collab"], help="執行模式")
    parser.add_argument("--config", default="config.yaml", help="指定設定檔路徑")
    parser.add_argument("--file", help="指定目標檔案 (用於 collab 模式)")

    args = parser.parse_args()

    print(f"🚀 Starting Gemini C++ Generator in [{args.mode.upper()}] mode...")

    if args.mode == "watch":
        monitor = MonitorSystem()
        monitor.start()
    elif args.mode == "undo":
        git = GitManager()
        if git.undo_last_ai_commit():
            print("Successfully reverted the last AI generation.")
        else:
            print("Failed to undo (Last commit was not by AI, or repository is clean).")
    elif args.mode == "batch":
        print("Running Batch generation...")
        batch_gen = BatchGenerator(args.config)
        batch_gen.run()
    elif args.mode == "cog":
        print("Running cog in-place generation...")
        runner = CogRunner()
        runner.process_all()
    elif args.mode == "collab":
        if not args.file:
            print("Error: --file <path> is required for collab mode.")
            return
        
        from scripts.llm_agent import CodeGenAgent
        from scripts.config_loader import Config
        import os
        
        cfg = Config()
        agent = CodeGenAgent(cfg)
        
        if os.path.exists(args.file):
            with open(args.file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 讀取 definitions 作為上下文
            defs_context = ""
            def_path = "definitions/SpaceCombat.json"
            if os.path.exists(def_path):
                with open(def_path, 'r', encoding='utf-8') as df:
                    defs_context = df.read()
                    
            suggestion = agent.suggest_cog_update(args.file, content, defs_context)
            print("\n--- AI Suggestion for Collaboration ---")
            print(suggestion)
            print("----------------------------------------\n")
        else:
            print(f"Error: File {args.file} not found.")

if __name__ == "__main__":
    main()
