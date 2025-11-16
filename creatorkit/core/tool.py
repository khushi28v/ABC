"""
Tool Framework
Defines base classes for custom tools that agents can use
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Dict, Optional, Callable
import structlog


logger = structlog.get_logger()


@dataclass
class ToolResult:
    """Result from a tool execution"""
    success: bool
    data: Optional[Any] = None
    error: Optional[str] = None
    metadata: Dict[str, Any] = None

    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}

    def to_dict(self) -> Dict[str, Any]:
        return {
            "success": self.success,
            "data": self.data,
            "error": self.error,
            "metadata": self.metadata,
        }


class Tool(ABC):
    """
    Base class for all tools

    Tools are reusable functions that agents can call to:
    - Fetch data (market research, trends)
    - Process information (generate hashtags, analyze content)
    - External actions (schedule posts, save files)
    """

    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
        self.logger = logger.bind(tool=name)

    @abstractmethod
    async def execute(self, **kwargs) -> ToolResult:
        """
        Execute the tool with given parameters

        Args:
            **kwargs: Tool-specific parameters

        Returns:
            ToolResult with success status and data/error
        """
        pass

    def validate_params(self, required: list, provided: dict) -> Optional[str]:
        """
        Validate required parameters

        Returns:
            Error message if validation fails, None if OK
        """
        missing = [p for p in required if p not in provided]
        if missing:
            return f"Missing required parameters: {', '.join(missing)}"
        return None

    async def __call__(self, **kwargs) -> ToolResult:
        """Allow tool to be called directly"""
        return await self.execute(**kwargs)


class FunctionTool(Tool):
    """
    Wrapper to convert a regular function into a Tool
    """

    def __init__(
        self,
        name: str,
        description: str,
        func: Callable,
        is_async: bool = False
    ):
        super().__init__(name, description)
        self.func = func
        self.is_async = is_async

    async def execute(self, **kwargs) -> ToolResult:
        """Execute the wrapped function"""
        try:
            if self.is_async:
                result = await self.func(**kwargs)
            else:
                result = self.func(**kwargs)

            return ToolResult(success=True, data=result)

        except Exception as e:
            self.logger.error("function_tool_error", error=str(e))
            return ToolResult(success=False, error=str(e))
