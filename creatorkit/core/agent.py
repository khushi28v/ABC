"""
Core Agent Framework
Provides base class for all specialized agents with memory, tools, and observability
"""

import asyncio
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Callable
from enum import Enum
import structlog

from .memory import Memory
from .tool import Tool, ToolResult


logger = structlog.get_logger()


class AgentStatus(Enum):
    IDLE = "idle"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    WAITING = "waiting"


@dataclass
class AgentConfig:
    """Configuration for an agent"""
    name: str
    description: str
    model: str = "gpt-4-turbo-preview"
    temperature: float = 0.7
    max_tokens: int = 2000
    timeout: int = 300
    max_retries: int = 3
    tools: List[Tool] = field(default_factory=list)
    system_prompt: Optional[str] = None
    tags: Dict[str, str] = field(default_factory=dict)


@dataclass
class AgentMetrics:
    """Metrics for agent execution"""
    start_time: float = 0.0
    end_time: float = 0.0
    total_tokens: int = 0
    prompt_tokens: int = 0
    completion_tokens: int = 0
    tool_calls: int = 0
    retries: int = 0
    errors: List[str] = field(default_factory=list)

    @property
    def duration(self) -> float:
        if self.end_time > 0:
            return self.end_time - self.start_time
        return time.time() - self.start_time

    def to_dict(self) -> Dict[str, Any]:
        return {
            "duration": self.duration,
            "total_tokens": self.total_tokens,
            "prompt_tokens": self.prompt_tokens,
            "completion_tokens": self.completion_tokens,
            "tool_calls": self.tool_calls,
            "retries": self.retries,
            "error_count": len(self.errors),
        }


class Agent(ABC):
    """
    Base Agent class for all specialized agents

    Provides:
    - Memory management
    - Tool execution
    - Observability (logging, metrics)
    - Error handling and retries
    - Agent-to-Agent communication support
    """

    def __init__(
        self,
        config: AgentConfig,
        memory: Optional[Memory] = None,
        llm_client: Optional[Any] = None
    ):
        self.config = config
        self.memory = memory or Memory()
        self.llm_client = llm_client
        self.status = AgentStatus.IDLE
        self.metrics = AgentMetrics()
        self.logger = logger.bind(agent=config.name)

        # Register tools
        self.tools_map: Dict[str, Tool] = {}
        for tool in config.tools:
            self.register_tool(tool)

    def register_tool(self, tool: Tool) -> None:
        """Register a tool for this agent"""
        self.tools_map[tool.name] = tool
        self.logger.info("tool_registered", tool=tool.name)

    async def execute_tool(self, tool_name: str, **kwargs) -> ToolResult:
        """Execute a registered tool"""
        if tool_name not in self.tools_map:
            return ToolResult(
                success=False,
                error=f"Tool '{tool_name}' not found"
            )

        tool = self.tools_map[tool_name]
        self.metrics.tool_calls += 1

        self.logger.info("tool_executing", tool=tool_name, params=kwargs)

        try:
            result = await tool.execute(**kwargs)
            self.logger.info(
                "tool_completed",
                tool=tool_name,
                success=result.success
            )
            return result
        except Exception as e:
            self.logger.error("tool_failed", tool=tool_name, error=str(e))
            return ToolResult(success=False, error=str(e))

    @abstractmethod
    async def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Main execution method - must be implemented by subclasses

        Args:
            input_data: Input parameters for the agent

        Returns:
            Output data from the agent
        """
        pass

    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the agent with error handling, retries, and metrics
        """
        self.status = AgentStatus.RUNNING
        self.metrics.start_time = time.time()

        self.logger.info(
            "agent_started",
            input_keys=list(input_data.keys()),
            config=self.config.name
        )

        retries = 0
        last_error = None

        while retries <= self.config.max_retries:
            try:
                # Execute with timeout
                result = await asyncio.wait_for(
                    self.run(input_data),
                    timeout=self.config.timeout
                )

                self.status = AgentStatus.COMPLETED
                self.metrics.end_time = time.time()

                # Store result in memory
                self.memory.add(
                    role="assistant",
                    content=str(result),
                    metadata={
                        "agent": self.config.name,
                        "metrics": self.metrics.to_dict()
                    }
                )

                self.logger.info(
                    "agent_completed",
                    duration=self.metrics.duration,
                    output_keys=list(result.keys()) if isinstance(result, dict) else None
                )

                return result

            except asyncio.TimeoutError:
                last_error = f"Agent execution timed out after {self.config.timeout}s"
                self.logger.warning("agent_timeout", timeout=self.config.timeout)

            except Exception as e:
                last_error = str(e)
                self.logger.error("agent_error", error=str(e), retry=retries)
                self.metrics.errors.append(str(e))

            retries += 1
            self.metrics.retries = retries

            if retries <= self.config.max_retries:
                await asyncio.sleep(2 ** retries)  # Exponential backoff

        # All retries failed
        self.status = AgentStatus.FAILED
        self.metrics.end_time = time.time()

        self.logger.error(
            "agent_failed",
            retries=retries,
            error=last_error,
            duration=self.metrics.duration
        )

        raise Exception(f"Agent failed after {retries} retries: {last_error}")

    def get_metrics(self) -> Dict[str, Any]:
        """Get execution metrics"""
        return self.metrics.to_dict()

    def get_system_prompt(self) -> str:
        """Get the system prompt for this agent"""
        return self.config.system_prompt or self._default_system_prompt()

    def _default_system_prompt(self) -> str:
        """Default system prompt - can be overridden"""
        return f"""You are {self.config.name}, a specialized AI agent.
Description: {self.config.description}

You have access to the following tools:
{self._format_tools()}

Provide clear, concise, and actionable outputs.
"""

    def _format_tools(self) -> str:
        """Format available tools for prompt"""
        if not self.tools_map:
            return "No tools available."

        tools_desc = []
        for name, tool in self.tools_map.items():
            tools_desc.append(f"- {name}: {tool.description}")

        return "\n".join(tools_desc)
