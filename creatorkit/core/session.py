"""
Session Management
Tracks multi-agent workflows and maintains state across agent executions
"""

import uuid
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional
from enum import Enum

from .memory import Memory, MemoryStore


class SessionStatus(Enum):
    ACTIVE = "active"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class SessionConfig:
    """Configuration for a session"""
    topic: str
    niche: Optional[str] = None
    target_audience: Optional[str] = None
    content_types: List[str] = field(default_factory=list)
    custom_params: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AgentExecution:
    """Record of an agent execution within a session"""
    agent_name: str
    status: str
    start_time: datetime
    end_time: Optional[datetime] = None
    input_data: Dict[str, Any] = field(default_factory=dict)
    output_data: Dict[str, Any] = field(default_factory=dict)
    metrics: Dict[str, Any] = field(default_factory=dict)
    error: Optional[str] = None


class Session:
    """
    Session manages a complete content generation workflow

    Features:
    - Unique session ID
    - Configuration storage
    - Agent execution tracking
    - Shared memory across agents
    - Result aggregation
    """

    def __init__(
        self,
        config: SessionConfig,
        session_id: Optional[str] = None,
        memory_store: Optional[MemoryStore] = None
    ):
        self.session_id = session_id or str(uuid.uuid4())
        self.config = config
        self.status = SessionStatus.ACTIVE
        self.created_at = datetime.now()
        self.completed_at: Optional[datetime] = None

        # Memory management
        self.memory_store = memory_store or MemoryStore()
        self.memory = self.memory_store.get_or_create(self.session_id)

        # Track agent executions
        self.agent_executions: List[AgentExecution] = []

        # Aggregated results
        self.results: Dict[str, Any] = {}

    def record_agent_start(
        self,
        agent_name: str,
        input_data: Dict[str, Any]
    ) -> AgentExecution:
        """Record the start of an agent execution"""
        execution = AgentExecution(
            agent_name=agent_name,
            status="running",
            start_time=datetime.now(),
            input_data=input_data
        )
        self.agent_executions.append(execution)
        return execution

    def record_agent_complete(
        self,
        agent_name: str,
        output_data: Dict[str, Any],
        metrics: Optional[Dict[str, Any]] = None
    ) -> None:
        """Record the completion of an agent execution"""
        for execution in reversed(self.agent_executions):
            if execution.agent_name == agent_name and execution.status == "running":
                execution.status = "completed"
                execution.end_time = datetime.now()
                execution.output_data = output_data
                execution.metrics = metrics or {}

                # Store results
                self.results[agent_name] = output_data
                break

    def record_agent_failure(
        self,
        agent_name: str,
        error: str
    ) -> None:
        """Record an agent execution failure"""
        for execution in reversed(self.agent_executions):
            if execution.agent_name == agent_name and execution.status == "running":
                execution.status = "failed"
                execution.end_time = datetime.now()
                execution.error = error
                break

    def get_agent_result(self, agent_name: str) -> Optional[Dict[str, Any]]:
        """Get the result from a specific agent"""
        return self.results.get(agent_name)

    def complete(self) -> None:
        """Mark session as completed"""
        self.status = SessionStatus.COMPLETED
        self.completed_at = datetime.now()

    def fail(self) -> None:
        """Mark session as failed"""
        self.status = SessionStatus.FAILED
        self.completed_at = datetime.now()

    def get_summary(self) -> Dict[str, Any]:
        """Get a summary of the session"""
        duration = None
        if self.completed_at:
            duration = (self.completed_at - self.created_at).total_seconds()

        return {
            "session_id": self.session_id,
            "status": self.status.value,
            "config": {
                "topic": self.config.topic,
                "niche": self.config.niche,
                "target_audience": self.config.target_audience,
                "content_types": self.config.content_types,
            },
            "created_at": self.created_at.isoformat(),
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "duration_seconds": duration,
            "agents_executed": len(self.agent_executions),
            "results_count": len(self.results),
        }

    def get_detailed_report(self) -> Dict[str, Any]:
        """Get a detailed report of all agent executions"""
        executions = []
        for execution in self.agent_executions:
            exec_dict = {
                "agent_name": execution.agent_name,
                "status": execution.status,
                "start_time": execution.start_time.isoformat(),
                "end_time": execution.end_time.isoformat() if execution.end_time else None,
                "metrics": execution.metrics,
            }
            if execution.error:
                exec_dict["error"] = execution.error

            executions.append(exec_dict)

        return {
            **self.get_summary(),
            "agent_executions": executions,
            "results": self.results,
        }


class SessionManager:
    """
    Manages multiple sessions and provides persistence
    """

    def __init__(self, memory_store: Optional[MemoryStore] = None):
        self.memory_store = memory_store or MemoryStore()
        self.active_sessions: Dict[str, Session] = {}

    def create_session(self, config: SessionConfig) -> Session:
        """Create a new session"""
        session = Session(
            config=config,
            memory_store=self.memory_store
        )
        self.active_sessions[session.session_id] = session
        return session

    def get_session(self, session_id: str) -> Optional[Session]:
        """Get an existing session"""
        return self.active_sessions.get(session_id)

    def list_sessions(self) -> List[str]:
        """List all active session IDs"""
        return list(self.active_sessions.keys())

    def close_session(self, session_id: str) -> None:
        """Close and remove a session"""
        if session_id in self.active_sessions:
            session = self.active_sessions[session_id]
            if session.status == SessionStatus.ACTIVE:
                session.complete()
            del self.active_sessions[session_id]
