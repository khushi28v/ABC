"""Base agent implementation"""

import time
import uuid
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from datetime import datetime
from pydantic import BaseModel, Field

from ..config import get_settings
from ..observability import get_logger, MetricsCollector


class AgentResult(BaseModel):
    """Result from agent execution"""
    
    agent_name: str
    success: bool
    output: Any
    error: Optional[str] = None
    execution_time: float
    timestamp: datetime = Field(default_factory=datetime.now)
    metadata: Dict[str, Any] = Field(default_factory=dict)


class BaseAgent(ABC):
    """Base class for all agents"""
    
    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
        self.agent_id = str(uuid.uuid4())
        self.settings = get_settings()
        self.logger = get_logger(f"agent.{name}")
        self.metrics = MetricsCollector()
        self.tools: List[Any] = []
        
    def register_tool(self, tool: Any) -> None:
        """Register a tool for this agent"""
        self.tools.append(tool)
        self.logger.debug(f"Registered tool: {tool.name}")
    
    def execute(self, input_data: Dict[str, Any], context: Optional[Dict[str, Any]] = None) -> AgentResult:
        """Execute the agent with retry logic"""
        self.logger.info(f"Starting execution: {self.name}")
        start_time = time.time()
        
        context = context or {}
        retries = 0
        last_error = None
        
        while retries < self.settings.max_retries:
            try:
                # Pre-execution hook
                self._pre_execute(input_data, context)
                
                # Main execution
                output = self._execute(input_data, context)
                
                # Post-execution hook
                self._post_execute(output, context)
                
                execution_time = time.time() - start_time
                
                # Record metrics
                self.metrics.record_execution(
                    agent_name=self.name,
                    execution_time=execution_time,
                    success=True
                )
                
                self.logger.info(f"Execution successful: {self.name} ({execution_time:.2f}s)")
                
                return AgentResult(
                    agent_name=self.name,
                    success=True,
                    output=output,
                    execution_time=execution_time,
                    metadata={"retries": retries, "agent_id": self.agent_id}
                )
                
            except Exception as e:
                retries += 1
                last_error = str(e)
                self.logger.warning(f"Execution failed (attempt {retries}/{self.settings.max_retries}): {e}")
                
                if retries >= self.settings.max_retries:
                    break
                
                time.sleep(1 * retries)  # Exponential backoff
        
        execution_time = time.time() - start_time
        
        # Record failed metrics
        self.metrics.record_execution(
            agent_name=self.name,
            execution_time=execution_time,
            success=False
        )
        
        self.logger.error(f"Execution failed after {retries} retries: {self.name}")
        
        return AgentResult(
            agent_name=self.name,
            success=False,
            output=None,
            error=last_error,
            execution_time=execution_time,
            metadata={"retries": retries, "agent_id": self.agent_id}
        )
    
    def _pre_execute(self, input_data: Dict[str, Any], context: Dict[str, Any]) -> None:
        """Hook called before execution"""
        pass
    
    @abstractmethod
    def _execute(self, input_data: Dict[str, Any], context: Dict[str, Any]) -> Any:
        """Main execution logic - must be implemented by subclasses"""
        pass
    
    def _post_execute(self, output: Any, context: Dict[str, Any]) -> None:
        """Hook called after execution"""
        pass
    
    def call_agent(self, agent_name: str, input_data: Dict[str, Any]) -> AgentResult:
        """A2A protocol - call another agent"""
        self.logger.info(f"A2A call from {self.name} to {agent_name}")
        
        # This will be implemented by the coordinator
        # For now, log the intent
        from ..protocols import AgentRegistry
        
        target_agent = AgentRegistry.get_agent(agent_name)
        if target_agent:
            return target_agent.execute(input_data)
        else:
            self.logger.error(f"Agent not found: {agent_name}")
            return AgentResult(
                agent_name=agent_name,
                success=False,
                output=None,
                error=f"Agent not found: {agent_name}",
                execution_time=0.0
            )
