"""
Memory and Session Management
Provides short-term and long-term memory for agents
"""

import json
import time
from dataclasses import dataclass, field, asdict
from typing import Any, Dict, List, Optional
from collections import deque


@dataclass
class MemoryEntry:
    """Single memory entry"""
    role: str  # system, user, assistant, tool
    content: str
    timestamp: float = field(default_factory=time.time)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class Memory:
    """
    In-memory storage for agent conversations and context

    Features:
    - Rolling window of recent messages
    - Metadata storage
    - Token counting (approximate)
    - Serialization support
    """

    def __init__(self, max_entries: int = 100):
        self.max_entries = max_entries
        self.entries: deque[MemoryEntry] = deque(maxlen=max_entries)
        self.metadata: Dict[str, Any] = {}

    def add(
        self,
        role: str,
        content: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> None:
        """Add a new entry to memory"""
        entry = MemoryEntry(
            role=role,
            content=content,
            metadata=metadata or {}
        )
        self.entries.append(entry)

    def get_recent(self, n: int = 10) -> List[MemoryEntry]:
        """Get the n most recent entries"""
        return list(self.entries)[-n:]

    def get_all(self) -> List[MemoryEntry]:
        """Get all entries"""
        return list(self.entries)

    def get_by_role(self, role: str) -> List[MemoryEntry]:
        """Get all entries with a specific role"""
        return [e for e in self.entries if e.role == role]

    def clear(self) -> None:
        """Clear all entries"""
        self.entries.clear()

    def set_metadata(self, key: str, value: Any) -> None:
        """Set metadata"""
        self.metadata[key] = value

    def get_metadata(self, key: str, default: Any = None) -> Any:
        """Get metadata"""
        return self.metadata.get(key, default)

    def to_messages(self) -> List[Dict[str, str]]:
        """
        Convert memory to OpenAI-style messages format
        """
        messages = []
        for entry in self.entries:
            if entry.role in ["system", "user", "assistant"]:
                messages.append({
                    "role": entry.role,
                    "content": entry.content
                })
        return messages

    def approximate_tokens(self) -> int:
        """
        Approximate token count (rough estimate: 1 token ~= 4 chars)
        """
        total_chars = sum(len(e.content) for e in self.entries)
        return total_chars // 4

    def to_dict(self) -> Dict[str, Any]:
        """Serialize memory to dict"""
        return {
            "entries": [e.to_dict() for e in self.entries],
            "metadata": self.metadata,
            "max_entries": self.max_entries
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Memory":
        """Deserialize memory from dict"""
        memory = cls(max_entries=data.get("max_entries", 100))
        memory.metadata = data.get("metadata", {})

        for entry_data in data.get("entries", []):
            entry = MemoryEntry(**entry_data)
            memory.entries.append(entry)

        return memory

    def save_to_file(self, filepath: str) -> None:
        """Save memory to JSON file"""
        with open(filepath, 'w') as f:
            json.dump(self.to_dict(), f, indent=2)

    @classmethod
    def load_from_file(cls, filepath: str) -> "Memory":
        """Load memory from JSON file"""
        with open(filepath, 'r') as f:
            data = json.load(f)
        return cls.from_dict(data)


class MemoryStore:
    """
    Persistent memory store (could be backed by Redis, DB, etc.)
    For now, implements in-memory storage with session support
    """

    def __init__(self):
        self.sessions: Dict[str, Memory] = {}

    def get_or_create(self, session_id: str) -> Memory:
        """Get or create a memory instance for a session"""
        if session_id not in self.sessions:
            self.sessions[session_id] = Memory()
        return self.sessions[session_id]

    def save_session(self, session_id: str, memory: Memory) -> None:
        """Save a session's memory"""
        self.sessions[session_id] = memory

    def delete_session(self, session_id: str) -> None:
        """Delete a session's memory"""
        if session_id in self.sessions:
            del self.sessions[session_id]

    def list_sessions(self) -> List[str]:
        """List all session IDs"""
        return list(self.sessions.keys())

    def clear_all(self) -> None:
        """Clear all sessions"""
        self.sessions.clear()
