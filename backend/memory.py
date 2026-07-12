import json
from typing import List, Dict, Any

from .config import CACHE_DIR

class ConversationMemory:
    """Manages chat history and session memory for the user."""
    
    def __init__(self, session_id: str = "default_session"):
        self.session_id = session_id
        self.history_file = CACHE_DIR / f"chat_{session_id}.json"
        self._load()

    def _load(self):
        if self.history_file.exists():
            try:
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    self.messages = json.load(f)
            except Exception:
                self.messages = []
        else:
            self.messages = []

    def _save(self):
        with open(self.history_file, 'w', encoding='utf-8') as f:
            json.dump(self.messages, f, indent=2)

    def add_message(self, role: str, content: str):
        self.messages.append({"role": role, "content": content})
        self._save()

    def get_history(self) -> List[Dict[str, Any]]:
        return self.messages

    def clear(self):
        self.messages = []
        if self.history_file.exists():
            self.history_file.unlink()
