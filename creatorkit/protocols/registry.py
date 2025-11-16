"""Agent registry for A2A communication"""

from typing import Dict, Optional, Any
from ..observability import get_logger


class AgentRegistry:
    """Global registry for agent discovery and A2A calls"""
    
    _agents: Dict[str, Any] = {}
    _logger = get_logger("registry")
    
    @classmethod
    def register(cls, agent: Any) -> None:
        """Register an agent"""
        cls._agents[agent.name] = agent
        cls._logger.info(f"Registered agent: {agent.name}")
    
    @classmethod
    def unregister(cls, agent_name: str) -> bool:
        """Unregister an agent"""
        if agent_name in cls._agents:
            del cls._agents[agent_name]
            cls._logger.info(f"Unregistered agent: {agent_name}")
            return True
        return False
    
    @classmethod
    def get_agent(cls, agent_name: str) -> Optional[Any]:
        """Get an agent by name"""
        return cls._agents.get(agent_name)
    
    @classmethod
    def list_agents(cls) -> list:
        """List all registered agents"""
        return list(cls._agents.keys())
    
    @classmethod
    def clear(cls) -> None:
        """Clear all registered agents"""
        cls._agents.clear()
        cls._logger.info("Registry cleared")
