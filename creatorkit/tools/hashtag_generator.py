"""
Hashtag Generator Tool
Generates relevant hashtags for social media content
"""

import random
from typing import List, Dict

from creatorkit.core.tool import Tool, ToolResult


class HashtagGeneratorTool(Tool):
    """
    Generates optimized hashtags for content

    In production: Would use hashtag research APIs and historical data
    """

    def __init__(self):
        super().__init__(
            name="hashtag_generator",
            description="Generate optimized hashtags for social media content"
        )

    async def execute(self, **kwargs) -> ToolResult:
        """
        Generate hashtags

        Args:
            topic: Main topic
            keywords: List of keywords (optional)
            platform: Target platform (optional)
            count: Number of hashtags to generate (default: 30)

        Returns:
            ToolResult with hashtags
        """
        error = self.validate_params(["topic"], kwargs)
        if error:
            return ToolResult(success=False, error=error)

        topic = kwargs["topic"]
        keywords = kwargs.get("keywords", [])
        platform = kwargs.get("platform", "instagram")
        count = kwargs.get("count", 30)

        self.logger.info("generating_hashtags", topic=topic, count=count)

        try:
            hashtags = self._generate_hashtags(topic, keywords, platform, count)

            return ToolResult(
                success=True,
                data=hashtags,
                metadata={
                    "topic": topic,
                    "platform": platform,
                    "total_count": len(hashtags["all"]),
                }
            )

        except Exception as e:
            return ToolResult(success=False, error=str(e))

    def _generate_hashtags(
        self,
        topic: str,
        keywords: List[str],
        platform: str,
        count: int
    ) -> Dict[str, List[Dict[str, any]]]:
        """Generate categorized hashtags"""

        # Clean topic
        topic_clean = topic.replace(" ", "").lower()
        topic_words = topic.lower().split()

        # Generate hashtags by category
        high_volume = self._generate_category(
            "high",
            topic_clean,
            topic_words,
            5
        )

        medium_volume = self._generate_category(
            "medium",
            topic_clean,
            topic_words,
            10
        )

        niche = self._generate_category(
            "niche",
            topic_clean,
            topic_words,
            15
        )

        # Combine all
        all_hashtags = high_volume + medium_volume + niche

        # Add keyword-based hashtags
        for keyword in keywords[:5]:
            kw_clean = keyword.replace(" ", "").lower()
            all_hashtags.append({
                "tag": f"#{kw_clean}",
                "volume": random.choice(["medium", "niche"]),
                "relevance": random.randint(70, 95),
            })

        return {
            "high_volume": high_volume,
            "medium_volume": medium_volume,
            "niche": niche,
            "all": all_hashtags[:count],
            "recommended_mix": "Use 3-5 high volume, 5-8 medium, 10-15 niche for best reach"
        }

    def _generate_category(
        self,
        volume: str,
        topic: str,
        words: List[str],
        count: int
    ) -> List[Dict[str, any]]:
        """Generate hashtags for a volume category"""

        hashtags = []

        # Templates for different volumes
        if volume == "high":
            templates = [
                f"{topic}",
                f"{words[0]}tips",
                f"{words[0]}ideas",
                "contentcreator",
                "socialmedia",
            ]
            relevance_range = (60, 80)

        elif volume == "medium":
            templates = [
                f"{topic}tips",
                f"{topic}ideas",
                f"{topic}content",
                f"{topic}creator",
                f"{topic}community",
                f"{words[0]}tutorial",
                f"{words[0]}guide",
                f"{words[0]}hacks",
            ]
            relevance_range = (70, 90)

        else:  # niche
            templates = [
                f"{topic}daily",
                f"{topic}inspiration",
                f"{topic}strategy",
                f"{topic}growth",
                f"{topic}marketing",
                f"{topic}business",
                f"{topic}success",
                f"{topic}pro",
                f"{topic}expert",
                f"{topic}coach",
                f"learn{topic}",
                f"master{topic}",
            ]
            relevance_range = (80, 98)

        for template in templates[:count]:
            hashtags.append({
                "tag": f"#{template}",
                "volume": volume,
                "relevance": random.randint(*relevance_range),
            })

        return hashtags
