import subprocess
import os

class GitManager:
    def __init__(self, repo_path="."):
        self.repo_path = repo_path

    def _run_command(self, args):
        try:
            result = subprocess.run(
                args, 
                cwd=self.repo_path, 
                capture_output=True, 
                text=True, 
                check=True
            )
            return result.stdout.strip()
        except subprocess.CalledProcessError as e:
            print(f"Git Error: {e.stderr}")
            return None

    def commit_changes(self, file_path, message):
        """
        將指定檔案加入暫存並提交。
        """
        # 檢查是否有變動
        status = self._run_command(["git", "status", "--porcelain", file_path])
        if not status:
            print(f"No changes detected in {file_path}, skipping commit.")
            return False

        print(f"Committing changes for {file_path}...")
        self._run_command(["git", "add", file_path])
        self._run_command(["git", "commit", "-m", message])
        return True

    def get_last_commit_message(self):
        return self._run_command(["git", "log", "-1", "--pretty=%s"])

    def undo_last_ai_commit(self, force=False):
        """
        撤銷最後一次提交，前提是該提交必須帶有 AI-GEN 標籤。
        """
        msg = self.get_last_commit_message()
        if not msg:
            print("[GIT] No commits found to undo.")
            return False

        # 檢查是否為 AI 生成的提交
        if "[AI-GEN]" in msg or force:
            print(f"[GIT] Undoing last AI commit: {msg}")
            # 使用 git reset --hard 回到上一個版本 (會清除所有未提交變動，慎用)
            # 或者使用 git reset --soft 保留檔案但撤銷 commit
            self._run_command(["git", "reset", "--hard", "HEAD^"])
            return True
        else:
            print(f"[GIT] Last commit is NOT an AI-GEN commit. Manual undo required for safety.")
            return False
