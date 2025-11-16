"""Metrics collection for agents"""

import json
from typing import Dict, List, Any
from datetime import datetime
from pathlib import Path
from pydantic import BaseModel

from ..config import get_settings
from .logger import get_logger


class MetricEntry(BaseModel):
    """Single metric entry"""
    
    timestamp: datetime
    agent_name: str
    metric_type: str
    value: float
    metadata: Dict[str, Any] = {}


class MetricsCollector:
    """Collects and stores metrics"""
    
    def __init__(self):
        self.settings = get_settings()
        self.logger = get_logger("metrics")
        self.metrics: List[MetricEntry] = []
        self.enabled = self.settings.enable_metrics
    
    def record_execution(self, agent_name: str, execution_time: float, success: bool) -> None:
        """Record agent execution metrics"""
        
        if not self.enabled:
            return
        
        self.metrics.append(MetricEntry(
            timestamp=datetime.now(),
            agent_name=agent_name,
            metric_type="execution_time",
            value=execution_time,
            metadata={"success": success}
        ))
        
        self.logger.debug(f"Recorded execution metric: {agent_name} - {execution_time:.2f}s")
    
    def record_custom(self, agent_name: str, metric_type: str, value: float, metadata: Dict[str, Any] = None) -> None:
        """Record custom metric"""
        
        if not self.enabled:
            return
        
        self.metrics.append(MetricEntry(
            timestamp=datetime.now(),
            agent_name=agent_name,
            metric_type=metric_type,
            value=value,
            metadata=metadata or {}
        ))
        
        self.logger.debug(f"Recorded custom metric: {agent_name} - {metric_type} = {value}")
    
    def get_metrics(self, agent_name: Optional[str] = None) -> List[MetricEntry]:
        """Get metrics, optionally filtered by agent name"""
        
        if agent_name:
            return [m for m in self.metrics if m.agent_name == agent_name]
        return self.metrics
    
    def get_summary(self) -> Dict[str, Any]:
        """Get metrics summary"""
        
        if not self.metrics:
            return {"total_metrics": 0}
        
        summary = {
            "total_metrics": len(self.metrics),
            "agents": {},
            "total_execution_time": 0.0,
            "successful_executions": 0,
            "failed_executions": 0
        }
        
        for metric in self.metrics:
            # Per-agent summary
            if metric.agent_name not in summary["agents"]:
                summary["agents"][metric.agent_name] = {
                    "total_executions": 0,
                    "total_time": 0.0,
                    "successful": 0,
                    "failed": 0
                }
            
            if metric.metric_type == "execution_time":
                summary["agents"][metric.agent_name]["total_executions"] += 1
                summary["agents"][metric.agent_name]["total_time"] += metric.value
                summary["total_execution_time"] += metric.value
                
                if metric.metadata.get("success"):
                    summary["agents"][metric.agent_name]["successful"] += 1
                    summary["successful_executions"] += 1
                else:
                    summary["agents"][metric.agent_name]["failed"] += 1
                    summary["failed_executions"] += 1
        
        return summary
    
    def save(self, filename: Optional[str] = None) -> Path:
        """Save metrics to file"""
        
        if filename is None:
            filename = f"metrics_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        filepath = self.settings.logs_dir / filename
        
        data = {
            "summary": self.get_summary(),
            "metrics": [
                {
                    "timestamp": m.timestamp.isoformat(),
                    "agent_name": m.agent_name,
                    "metric_type": m.metric_type,
                    "value": m.value,
                    "metadata": m.metadata
                }
                for m in self.metrics
            ]
        }
        
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
        
        self.logger.info(f"Metrics saved to: {filepath}")
        return filepath
    
    def clear(self) -> None:
        """Clear all metrics"""
        self.metrics.clear()
        self.logger.debug("Metrics cleared")
