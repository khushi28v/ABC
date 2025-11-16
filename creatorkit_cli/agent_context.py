"""Shared context and data structures for CreatorKit agents."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Mapping, MutableMapping, Optional


@dataclass(frozen=True)
class GenerationRequest:
    """Parameters provided by the CLI to kick off a content planning session."""

    topic: str
    audience: Optional[str] = None
    tone: Optional[str] = None
    platform: Optional[str] = None
    goals: Optional[str] = None


@dataclass
class AgentContext:
    """Runtime context shared across agents during a workflow execution."""

    request: GenerationRequest
    memory: "SessionMemory"
    tools: Mapping[str, "ToolCallable"]
    logger: "AgentLogger"
    metrics: "MetricsTracker"
    evaluation: "EvaluationPipeline"
    protocol: "A2AProtocol"
    shared_state: MutableMapping[str, Any] = field(default_factory=dict)

    def with_updates(self, **updates: Any) -> "AgentContext":
        new_state = dict(self.shared_state)
        new_state.update(updates)
        return AgentContext(
            request=self.request,
            memory=self.memory,
            tools=self.tools,
            logger=self.logger,
            metrics=self.metrics,
            evaluation=self.evaluation,
            protocol=self.protocol,
            shared_state=new_state,
        )

    def get_tool(self, name: str) -> "ToolCallable":
        try:
            return self.tools[name]
        except KeyError as exc:
            raise KeyError(f"Tool '{name}' is not registered") from exc


@dataclass
class AgentOutput:
    """Structured payload emitted by an agent."""

    agent: str
    content: Dict[str, Any]
    summary: str
    meta: Dict[str, Any] = field(default_factory=dict)
    evaluation: Optional[Dict[str, Any]] = None

    def attach_evaluation(self, result: Dict[str, Any]) -> None:
        self.evaluation = result


# Type aliases for forward references
ToolCallable = Any


class SessionMemory:  # pragma: no cover - runtime type checking
    pass


class AgentLogger:  # pragma: no cover - runtime type checking
    def log(self, agent: str, message: str) -> None: ...


class MetricsTracker:  # pragma: no cover - runtime type checking
    def record_run(self, agent: str, duration_seconds: float) -> None: ...

    def record_evaluation(self, agent: str, scores: Mapping[str, Any]) -> None: ...


class EvaluationPipeline:  # pragma: no cover - runtime type checking
    def evaluate(self, output: AgentOutput) -> Dict[str, Any]: ...


class A2AProtocol:  # pragma: no cover - runtime type checking
    def publish(self, agent: str, payload: Dict[str, Any]) -> None: ...

    def request(self, agent: str, key: str) -> Optional[Dict[str, Any]]: ...

