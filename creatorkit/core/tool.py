"""Tool system for agents"""

from typing import Any, Callable, Dict, Optional
from pydantic import BaseModel, Field
from functools import wraps

from ..observability import get_logger


class Tool(BaseModel):
    """Tool definition"""
    
    name: str
    description: str
    function: Any = Field(exclude=True)
    parameters: Dict[str, Any] = Field(default_factory=dict)
    
    class Config:
        arbitrary_types_allowed = True
    
    def execute(self, **kwargs) -> Any:
        """Execute the tool"""
        logger = get_logger(f"tool.{self.name}")
        logger.debug(f"Executing tool: {self.name}")
        
        try:
            result = self.function(**kwargs)
            logger.debug(f"Tool execution successful: {self.name}")
            return result
        except Exception as e:
            logger.error(f"Tool execution failed: {self.name} - {e}")
            raise


def tool(name: str, description: str, parameters: Optional[Dict[str, Any]] = None):
    """Decorator to register a function as a tool"""
    
    def decorator(func: Callable) -> Tool:
        @wraps(func)
        def wrapper(*args, **kwargs):
            return func(*args, **kwargs)
        
        return Tool(
            name=name,
            description=description,
            function=wrapper,
            parameters=parameters or {}
        )
    
    return decorator


# Built-in tools

@tool(
    name="content_analyzer",
    description="Analyze content for quality and engagement potential",
    parameters={"content": "str", "content_type": "str"}
)
def content_analyzer(content: str, content_type: str) -> Dict[str, Any]:
    """Analyze content quality"""
    
    # Simple heuristic-based analysis
    word_count = len(content.split())
    char_count = len(content)
    
    # Engagement score based on length and structure
    engagement_score = min(100, (word_count / 10) * 10)
    
    # Quality score based on various factors
    quality_score = 75  # Base score
    
    if word_count > 50:
        quality_score += 10
    if "?" in content or "!" in content:
        quality_score += 5
    
    quality_score = min(100, quality_score)
    
    return {
        "word_count": word_count,
        "char_count": char_count,
        "engagement_score": engagement_score,
        "quality_score": quality_score,
        "content_type": content_type
    }


@tool(
    name="hashtag_generator",
    description="Generate relevant hashtags for content",
    parameters={"topic": "str", "count": "int"}
)
def hashtag_generator(topic: str, count: int = 10) -> List[str]:
    """Generate hashtags based on topic"""
    
    # Simple hashtag generation
    base_tags = [
        f"#{topic.replace(' ', '')}",
        f"#{topic.replace(' ', '')}Content",
        "#ContentCreator",
        "#SocialMedia",
        "#DigitalMarketing",
        "#ContentMarketing",
        "#CreativeContent",
        "#Viral",
        "#Trending",
        "#Engagement"
    ]
    
    return base_tags[:count]


@tool(
    name="schedule_optimizer",
    description="Optimize posting schedule based on best practices",
    parameters={"content_count": "int", "days": "int"}
)
def schedule_optimizer(content_count: int, days: int = 7) -> List[Dict[str, str]]:
    """Generate optimized posting schedule"""
    
    # Best posting times (general social media best practices)
    best_times = [
        "09:00 AM",
        "12:00 PM",
        "03:00 PM",
        "06:00 PM",
        "08:00 PM"
    ]
    
    days_of_week = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    
    schedule = []
    time_idx = 0
    day_idx = 0
    
    for i in range(content_count):
        schedule.append({
            "day": days_of_week[day_idx % 7],
            "time": best_times[time_idx % len(best_times)],
            "slot": i + 1
        })
        
        time_idx += 1
        if time_idx % len(best_times) == 0:
            day_idx += 1
    
    return schedule[:content_count]
