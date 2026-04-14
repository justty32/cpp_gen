import argparse
import sys
from scripts.monitor import MonitorSystem
from scripts.config_loader import Config
# from scripts.batch_gen import BatchGenerator # 預留給未來
from scripts.cog_runner import CogRunner

def main():
    parser = argparse.ArgumentParser(description="Gemini C++ Code Generator (POC)")
    parser.add_argument("mode", choices=["watch", "batch", "cog"], help="執行模式")
    parser.add_argument("--config", default="config.yaml", help="指定設定檔路徑")

    args = parser.parse_args()

    print(f"🚀 Starting Gemini C++ Generator in [{args.mode.upper()}] mode...")

    if args.mode == "watch":
        monitor = MonitorSystem()
        monitor.start()
    elif args.mode == "batch":
        print("Batch mode is under construction! 🚧")
        # batch_gen = BatchGenerator(args.config)
        # batch_gen.run()
    elif args.mode == "cog":
        print("Running cog in-place generation...")
        runner = CogRunner()
        runner.process_all()

if __name__ == "__main__":
    main()
