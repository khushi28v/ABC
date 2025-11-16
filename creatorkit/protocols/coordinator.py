"""Coordinator for multi-agent orchestration"""

import asyncio
from typing import Dict, List, Any, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed

from ..core import AgentResult
from ..observability import get_logger
from .registry import AgentRegistry


class Coordinator:
    """Coordinates multiple agents for complex workflows"""
    
    def __init__(self):
        self.logger = get_logger("coordinator")
        self.registry = AgentRegistry
    
    def execute_sequential(self, workflow: List[Dict[str, Any]]) -> List[AgentResult]:
        """Execute agents sequentially"""
        
        self.logger.info(f"Starting sequential execution: {len(workflow)} agents")
        results = []
        context = {}
        
        for step in workflow:
            agent_name = step["agent"]
            input_data = step.get("input", {})
            
            # Merge previous results into context
            if results:
                context["previous_results"] = [r.model_dump() for r in results]
            
            agent = self.registry.get_agent(agent_name)
            if not agent:
                self.logger.error(f"Agent not found: {agent_name}")
                results.append(AgentResult(
                    agent_name=agent_name,
                    success=False,
                    output=None,
                    error=f"Agent not found: {agent_name}",
                    execution_time=0.0
                ))
                continue
            
            self.logger.info(f"Executing agent: {agent_name}")
            result = agent.execute(input_data, context)
            results.append(result)
            
            # Stop on failure if specified
            if not result.success and step.get("stop_on_failure", False):
                self.logger.warning(f"Stopping workflow due to failure: {agent_name}")
                break
        
        self.logger.info(f"Sequential execution complete: {len(results)} results")
        return results
    
    def execute_parallel(self, agents: List[str], input_data: Dict[str, Any]) -> List[AgentResult]:
        """Execute multiple agents in parallel"""
        
        self.logger.info(f"Starting parallel execution: {len(agents)} agents")
        results = []
        
        with ThreadPoolExecutor(max_workers=len(agents)) as executor:
            futures = {}
            
            for agent_name in agents:
                agent = self.registry.get_agent(agent_name)
                if not agent:
                    self.logger.error(f"Agent not found: {agent_name}")
                    continue
                
                future = executor.submit(agent.execute, input_data)
                futures[future] = agent_name
            
            for future in as_completed(futures):
                agent_name = futures[future]
                try:
                    result = future.result()
                    results.append(result)
                    self.logger.info(f"Agent completed: {agent_name}")
                except Exception as e:
                    self.logger.error(f"Agent failed: {agent_name} - {e}")
                    results.append(AgentResult(
                        agent_name=agent_name,
                        success=False,
                        output=None,
                        error=str(e),
                        execution_time=0.0
                    ))
        
        self.logger.info(f"Parallel execution complete: {len(results)} results")
        return results
    
    def execute_hybrid(self, workflow: List[Dict[str, Any]]) -> List[AgentResult]:
        """Execute workflow with both sequential and parallel steps"""
        
        self.logger.info("Starting hybrid execution")
        all_results = []
        context = {}
        
        for step in workflow:
            if step["type"] == "sequential":
                agent_name = step["agent"]
                input_data = step.get("input", {})
                
                if all_results:
                    context["previous_results"] = [r.model_dump() for r in all_results]
                
                agent = self.registry.get_agent(agent_name)
                if agent:
                    result = agent.execute(input_data, context)
                    all_results.append(result)
            
            elif step["type"] == "parallel":
                agents = step["agents"]
                input_data = step.get("input", {})
                
                if all_results:
                    input_data["previous_results"] = [r.model_dump() for r in all_results]
                
                results = self.execute_parallel(agents, input_data)
                all_results.extend(results)
        
        self.logger.info(f"Hybrid execution complete: {len(all_results)} results")
        return all_results
