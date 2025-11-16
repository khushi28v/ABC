"""Memory management for agents"""

import json
from pathlib import Path
from typing import Any, Dict, Optional
from datetime import datetime
from pydantic import BaseModel

from ..config import get_settings
from ..observability import get_logger


class MemoryEntry(BaseModel):
    """Single memory entry"""
    
    key: str
    value: Any
    timestamp: datetime = datetime.now()
    metadata: Dict[str, Any] = {}


class MemoryManager:
    """Manages session and persistent memory for agents"""
    
    def __init__(self, session_id: Optional[str] = None):
        self.settings = get_settings()
        self.logger = get_logger("memory")
        self.session_id = session_id or datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Session memory (in-memory)
        self.session_memory: Dict[str, MemoryEntry] = {}
        
        # Persistent memory paths
        self.session_file = self.settings.memory_dir / f"session_{self.session_id}.json"
        self.persistent_file = self.settings.memory_dir / "persistent.json"
        
        # Load persistent memory
        self.persistent_memory = self._load_persistent()
        
        self.logger.info(f"Memory manager initialized for session: {self.session_id}")
    
    def store(self, key: str, value: Any, persistent: bool = False, metadata: Optional[Dict[str, Any]] = None) -> None:
        """Store a value in memory"""
        
        entry = MemoryEntry(
            key=key,
            value=value,
            timestamp=datetime.now(),
            metadata=metadata or {}
        )
        
        if persistent:
            self.persistent_memory[key] = entry
            self._save_persistent()
            self.logger.debug(f"Stored persistent memory: {key}")
        else:
            self.session_memory[key] = entry
            self.logger.debug(f"Stored session memory: {key}")
    
    def retrieve(self, key: str, default: Any = None) -> Any:
        """Retrieve a value from memory"""
        
        # Check session memory first
        if key in self.session_memory:
            return self.session_memory[key].value
        
        # Then check persistent memory
        if key in self.persistent_memory:
            return self.persistent_memory[key].value
        
        return default
    
    def delete(self, key: str, persistent: bool = False) -> bool:
        """Delete a value from memory"""
        
        if persistent:
            if key in self.persistent_memory:
                del self.persistent_memory[key]
                self._save_persistent()
                self.logger.debug(f"Deleted persistent memory: {key}")
                return True
        else:
            if key in self.session_memory:
                del self.session_memory[key]
                self.logger.debug(f"Deleted session memory: {key}")
                return True
        
        return False
    
    def list_keys(self, persistent: bool = False) -> list:
        """List all keys in memory"""
        
        if persistent:
            return list(self.persistent_memory.keys())
        else:
            return list(self.session_memory.keys())
    
    def save_session(self) -> None:
        """Save session memory to disk"""
        
        data = {
            key: {
                "value": entry.value,
                "timestamp": entry.timestamp.isoformat(),
                "metadata": entry.metadata
            }
            for key, entry in self.session_memory.items()
        }
        
        with open(self.session_file, 'w') as f:
            json.dump(data, f, indent=2)
        
        self.logger.info(f"Session memory saved: {self.session_file}")
    
    def load_session(self, session_id: str) -> bool:
        """Load a previous session from disk"""
        
        session_file = self.settings.memory_dir / f"session_{session_id}.json"
        
        if not session_file.exists():
            self.logger.warning(f"Session file not found: {session_file}")
            return False
        
        try:
            with open(session_file, 'r') as f:
                data = json.load(f)
            
            self.session_memory = {
                key: MemoryEntry(
                    key=key,
                    value=entry_data["value"],
                    timestamp=datetime.fromisoformat(entry_data["timestamp"]),
                    metadata=entry_data.get("metadata", {})
                )
                for key, entry_data in data.items()
            }
            
            self.session_id = session_id
            self.logger.info(f"Session loaded: {session_id}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to load session: {e}")
            return False
    
    def _load_persistent(self) -> Dict[str, MemoryEntry]:
        """Load persistent memory from disk"""
        
        if not self.persistent_file.exists():
            return {}
        
        try:
            with open(self.persistent_file, 'r') as f:
                data = json.load(f)
            
            return {
                key: MemoryEntry(
                    key=key,
                    value=entry_data["value"],
                    timestamp=datetime.fromisoformat(entry_data["timestamp"]),
                    metadata=entry_data.get("metadata", {})
                )
                for key, entry_data in data.items()
            }
            
        except Exception as e:
            self.logger.error(f"Failed to load persistent memory: {e}")
            return {}
    
    def _save_persistent(self) -> None:
        """Save persistent memory to disk"""
        
        data = {
            key: {
                "value": entry.value,
                "timestamp": entry.timestamp.isoformat(),
                "metadata": entry.metadata
            }
            for key, entry in self.persistent_memory.items()
        }
        
        with open(self.persistent_file, 'w') as f:
            json.dump(data, f, indent=2)
    
    def get_context(self) -> Dict[str, Any]:
        """Get full context from both session and persistent memory"""
        
        context = {}
        
        # Add persistent memory
        for key, entry in self.persistent_memory.items():
            context[f"persistent_{key}"] = entry.value
        
        # Add session memory
        for key, entry in self.session_memory.items():
            context[f"session_{key}"] = entry.value
        
        return context
