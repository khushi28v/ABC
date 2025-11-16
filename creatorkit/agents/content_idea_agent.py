"""Content Idea Generation Agent"""

from typing import Dict, Any, List
from ..core import BaseAgent


class ContentIdeaAgent(BaseAgent):
    """Generates creative content ideas based on topic and platform"""
    
    def __init__(self):
        super().__init__(
            name="content_idea_agent",
            description="Generates creative content ideas for social media"
        )
    
    def _execute(self, input_data: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Generate content ideas"""
        
        topic = input_data.get("topic", "general")
        platform = input_data.get("platform", "instagram")
        count = input_data.get("count", 5)
        
        self.logger.info(f"Generating {count} content ideas for topic: {topic}")
        
        # Generate ideas based on topic
        ideas = self._generate_ideas(topic, platform, count)
        
        return {
            "topic": topic,
            "platform": platform,
            "ideas": ideas,
            "count": len(ideas)
        }
    
    def _generate_ideas(self, topic: str, platform: str, count: int) -> List[Dict[str, Any]]:
        """Generate content ideas"""
        
        # Content idea templates
        templates = [
            {
                "title": f"5 Things You Didn't Know About {topic.title()}",
                "type": "educational",
                "format": "carousel",
                "hook": f"Think you know everything about {topic}? Think again!"
            },
            {
                "title": f"Behind the Scenes: {topic.title()} Process",
                "type": "behind_the_scenes",
                "format": "reel",
                "hook": f"Ever wondered how {topic} really works?"
            },
            {
                "title": f"Common {topic.title()} Mistakes to Avoid",
                "type": "tips",
                "format": "carousel",
                "hook": f"Don't make these {topic} mistakes!"
            },
            {
                "title": f"Day in the Life: {topic.title()} Edition",
                "type": "lifestyle",
                "format": "reel",
                "hook": f"Follow me through a day of {topic}!"
            },
            {
                "title": f"{topic.title()} Transformation: Before & After",
                "type": "transformation",
                "format": "reel",
                "hook": f"You won't believe this {topic} transformation!"
            },
            {
                "title": f"Quick {topic.title()} Tutorial",
                "type": "tutorial",
                "format": "reel",
                "hook": f"Learn {topic} in 60 seconds!"
            },
            {
                "title": f"My Favorite {topic.title()} Tools",
                "type": "recommendation",
                "format": "carousel",
                "hook": f"These {topic} tools changed everything for me!"
            },
            {
                "title": f"{topic.title()} Myths Debunked",
                "type": "educational",
                "format": "carousel",
                "hook": f"Let's bust some {topic} myths!"
            },
            {
                "title": f"Why {topic.title()} Matters in 2024",
                "type": "opinion",
                "format": "reel",
                "hook": f"Here's why {topic} is more important than ever!"
            },
            {
                "title": f"{topic.title()} Challenge: Can You Do It?",
                "type": "challenge",
                "format": "reel",
                "hook": f"I'm challenging you to try this {topic} challenge!"
            }
        ]
        
        # Return requested number of ideas
        ideas = []
        for i in range(min(count, len(templates))):
            idea = templates[i].copy()
            idea["id"] = i + 1
            idea["platform"] = platform
            ideas.append(idea)
        
        return ideas
