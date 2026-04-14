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

    def get_last_commit_hash(self):
        return self._run_command(["git", "rev-parse", "HEAD"])

    def rollback_file(self, file_path):
        """
        將檔案回退到上一個版本。
        """
        print(f"Rolling back {file_path}...")
        return self._run_command(["git", "checkout", "HEAD", "--", file_path])
