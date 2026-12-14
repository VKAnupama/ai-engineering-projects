from collections import deque

class Conversation:
    """Small in-memory conversation history; cleared when the server restarts."""
    def __init__(self, max_messages=12):
        self.messages = deque(maxlen=max_messages)

    def add(self, role, content):
        self.messages.append({"role": role, "content": content})

    def get_history(self):
        return list(self.messages)
