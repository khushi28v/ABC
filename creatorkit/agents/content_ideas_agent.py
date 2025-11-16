"""
Content Ideas Agent
Generates creative content ideas based on trends and research
"""

from typing import Dict, Any, List
import json

from creatorkit.core.agent import Agent, AgentConfig
from creatorkit.tools import TrendAnalyzerTool, MarketResearchTool


class ContentIdeasAgent(Agent):
    """
    Generates content ideas using trend analysis and market research

    This agent:
    1. Analyzes current trends
    2. Performs market research
    3. Generates creative content ideas
    4. Categorizes ideas by type and priority
    """

    def __init__(self, llm_client=None, memory=None):
        config = AgentConfig(
            name="ContentIdeasAgent",
            description="Generates creative content ideas based on trends and market research",
            model="gpt-4-turbo-preview",
            temperature=0.8,  # Higher for creativity
            max_tokens=2000,
            tools=[
                TrendAnalyzerTool(),
                MarketResearchTool(),
            ],
            system_prompt=self._get_system_prompt()
        )
        super().__init__(config, memory, llm_client)

    def _get_system_prompt(self) -> str:
        return """You are a creative content strategist specializing in social media content ideation.

Your role:
- Analyze trends and market data
- Generate unique, engaging content ideas
- Consider audience pain points and interests
- Create diverse content formats (educational, entertaining, inspirational)
- Ensure ideas are actionable and platform-optimized

Output Format:
Return a JSON object with content ideas, categorized by:
- type (educational, entertainment, behind-the-scenes, testimonial, etc.)
- priority (high, medium, low)
- estimated_engagement (high, medium, low)
- required_resources (simple, moderate, complex)

Be creative, data-driven, and audience-focused.
"""

    async def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate content ideas

        Args:
            input_data: {
                "topic": str,
                "niche": str,
                "target_audience": str (optional),
                "count": int (default: 10),
                "platform": str (optional)
            }

        Returns:
            {
                "ideas": List[ContentIdea],
                "trends_used": Dict,
                "research_data": Dict
            }
        """
        topic = input_data["topic"]
        niche = input_data["niche"]
        target_audience = input_data.get("target_audience", "general")
        count = input_data.get("count", 10)
        platform = input_data.get("platform", "instagram")

        self.logger.info("generating_ideas", topic=topic, count=count)

        # Step 1: Analyze trends
        trend_result = await self.execute_tool(
            "trend_analyzer",
            topic=topic,
            niche=niche,
            platform=platform
        )

        if not trend_result.success:
            raise Exception(f"Trend analysis failed: {trend_result.error}")

        trends = trend_result.data

        # Step 2: Market research
        research_result = await self.execute_tool(
            "market_research",
            topic=topic,
            niche=niche,
            target_audience=target_audience
        )

        if not research_result.success:
            raise Exception(f"Market research failed: {research_result.error}")

        research = research_result.data

        # Step 3: Generate ideas using LLM
        ideas = await self._generate_ideas_with_llm(
            topic=topic,
            niche=niche,
            target_audience=target_audience,
            trends=trends,
            research=research,
            count=count,
            platform=platform
        )

        # Step 4: Format and return
        return {
            "ideas": ideas,
            "trends_used": trends,
            "research_data": research,
            "metadata": {
                "topic": topic,
                "niche": niche,
                "platform": platform,
                "ideas_count": len(ideas)
            }
        }

    async def _generate_ideas_with_llm(
        self,
        topic: str,
        niche: str,
        target_audience: str,
        trends: Dict,
        research: Dict,
        count: int,
        platform: str
    ) -> List[Dict[str, Any]]:
        """
        Use LLM to generate creative ideas based on data

        In production, this would call OpenAI/Anthropic API
        For now, generates intelligent ideas based on the data
        """

        ideas = []

        # Use trending formats
        trending_formats = trends.get("trending_formats", [])
        content_angles = trends.get("content_angles", [])
        content_gaps = research.get("content_gaps", [])
        pain_points = research.get("audience_demographics", {}).get("pain_points", [])

        # Idea templates combining all insights
        idea_templates = [
            {
                "title": f"How to Master {topic}: {content_angles[0] if content_angles else 'Complete Guide'}",
                "type": "educational",
                "format": "tutorial",
                "description": f"Step-by-step guide teaching {target_audience} about {topic}",
                "priority": "high",
                "estimated_engagement": "high",
                "required_resources": "moderate",
                "hook": f"Struggling with {topic}? Here's what you need to know...",
                "target_pain_point": pain_points[0] if pain_points else f"Learning {topic}"
            },
            {
                "title": f"5 Common {topic} Mistakes (And How to Fix Them)",
                "type": "educational",
                "format": "listicle",
                "description": f"Highlighting common pitfalls in {niche}",
                "priority": "high",
                "estimated_engagement": "high",
                "required_resources": "simple",
                "hook": "Are you making these mistakes?",
                "target_pain_point": pain_points[1] if len(pain_points) > 1 else "Avoiding mistakes"
            },
            {
                "title": f"Behind the Scenes: My {topic} Process",
                "type": "behind-the-scenes",
                "format": "vlog",
                "description": f"Authentic look at working with {topic}",
                "priority": "medium",
                "estimated_engagement": "medium",
                "required_resources": "simple",
                "hook": "Here's what nobody tells you about...",
                "target_pain_point": "Authenticity and transparency"
            },
            {
                "title": f"{topic} Tips That Actually Work",
                "type": "educational",
                "format": "quick_tips",
                "description": f"Actionable tips for immediate results",
                "priority": "high",
                "estimated_engagement": "high",
                "required_resources": "simple",
                "hook": "Save this for later!",
                "target_pain_point": "Need practical advice"
            },
            {
                "title": f"The Ultimate {topic} Checklist",
                "type": "resource",
                "format": "carousel",
                "description": f"Comprehensive checklist for {niche}",
                "priority": "medium",
                "estimated_engagement": "medium",
                "required_resources": "moderate",
                "hook": "Screenshot this checklist!",
                "target_pain_point": "Need organization and structure"
            },
            {
                "title": f"My {topic} Journey: From Zero to Hero",
                "type": "inspirational",
                "format": "story",
                "description": f"Personal transformation story in {niche}",
                "priority": "medium",
                "estimated_engagement": "high",
                "required_resources": "simple",
                "hook": "A year ago, I had no idea about {topic}...",
                "target_pain_point": "Motivation and inspiration"
            },
            {
                "title": f"Tools I Use for {topic} (You Need These!)",
                "type": "resource",
                "format": "product_showcase",
                "description": f"Essential tools and resources for {niche}",
                "priority": "medium",
                "estimated_engagement": "medium",
                "required_resources": "simple",
                "hook": "These tools changed everything for me",
                "target_pain_point": content_gaps[0] if content_gaps else "Finding resources"
            },
            {
                "title": f"Q&A: Your {topic} Questions Answered",
                "type": "educational",
                "format": "q_and_a",
                "description": f"Addressing common questions about {topic}",
                "priority": "medium",
                "estimated_engagement": "high",
                "required_resources": "simple",
                "hook": "You asked, I'm answering!",
                "target_pain_point": "Confusion and questions"
            },
            {
                "title": f"{topic} Trends to Watch in 2025",
                "type": "educational",
                "format": "analysis",
                "description": f"Upcoming trends and predictions for {niche}",
                "priority": "high",
                "estimated_engagement": "medium",
                "required_resources": "moderate",
                "hook": f"The future of {topic} is changing...",
                "target_pain_point": "Staying current"
            },
            {
                "title": f"Day in the Life: Working with {topic}",
                "type": "lifestyle",
                "format": "vlog",
                "description": f"Realistic day-in-the-life content",
                "priority": "low",
                "estimated_engagement": "medium",
                "required_resources": "moderate",
                "hook": "Come spend the day with me!",
                "target_pain_point": "Relatability"
            },
            {
                "title": f"Before vs After: {topic} Transformation",
                "type": "inspirational",
                "format": "comparison",
                "description": f"Visual transformation using {topic}",
                "priority": "high",
                "estimated_engagement": "high",
                "required_resources": "simple",
                "hook": "The glow-up is real!",
                "target_pain_point": "Proof of results"
            },
            {
                "title": f"Collaborating with Others in {niche}",
                "type": "networking",
                "format": "interview",
                "description": f"Interview or collaboration content",
                "priority": "low",
                "estimated_engagement": "medium",
                "required_resources": "complex",
                "hook": "Today I'm chatting with...",
                "target_pain_point": "Building community"
            }
        ]

        # Select ideas up to count
        for i, template in enumerate(idea_templates[:count]):
            template["id"] = f"idea_{i+1}"
            template["platform_optimized"] = platform
            ideas.append(template)

        return ideas
