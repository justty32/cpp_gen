import json
import os
import hashlib

class StateManager:
    """
    負責管理增量生成狀態。
    紀錄 (定義檔內容, 模板內容, Prompt內容) 的雜湊值。
    """
    def __init__(self, state_file=".gen_state.json"):
        self.state_file = state_file
        self.data = self._load_state()

    def _load_state(self):
        if os.path.exists(self.state_file):
            try:
                with open(self.state_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return {}
        return {}

    def save_state(self):
        with open(self.state_file, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, indent=2)

    def generate_checksum(self, *args):
        """為傳入的所有內容生成一個唯一的 SHA256 雜湊"""
        combined = "".join(str(a) for a in args)
        return hashlib.sha256(combined.encode('utf-8')).hexdigest()

    def is_changed(self, file_id, current_checksum):
        """檢查特定檔案的狀態是否與上次不同"""
        last_checksum = self.data.get(file_id)
        return last_checksum != current_checksum

    def update_checksum(self, file_id, checksum):
        self.data[file_id] = checksum
        self.save_state()
