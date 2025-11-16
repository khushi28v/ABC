"""
Caption Agent
Generates engaging captions with hashtags
"""

from typing import Dict, Any
from creatorkit.core.agent import Agent, AgentConfig
from creatorkit.tools import HashtagGeneratorTool, ContentValidatorTool


class CaptionAgent(Agent):
    """Generates social media captions with optimized hashtags"""

    def __init__(self, llm_client=None, memory=None):
        config = AgentConfig(
            name="CaptionAgent",
            description="Generates engaging captions with hashtags",
            model="gpt-4-turbo-preview",
            temperature=0.7,
            max_tokens=1000,
            tools=[HashtagGeneratorTool(), ContentValidatorTool()],
            system_prompt=self._get_system_prompt()
        )
        super().__init__(config, memory, llm_client)

    def _get_system_prompt(self) -> str:
        return """You are a social media caption writer.

Best practices:
- Start with a hook
- Use line breaks for readability
- Include emojis strategically
- Add CTA
- 3-5 high, 5-8 medium, 10-15 niche hashtags

Keep it authentic and engaging.
"""

    async def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate caption

        Args:
            input_data: {
                "idea": Dict,
                "length": str (short/medium/long),
                "platform": str
            }

        Returns:
            {
                "caption": str,
                "hashtags": List[str],
                "validation": Dict
            }
        """
        idea = input_data["idea"]
        length = input_data.get("length", "medium")
        platform = input_data.get("platform", "instagram")
        topic = input_data.get("topic", "")

        self.logger.info("generating_caption", platform=platform)

        # Generate hashtags first
        hashtag_result = await self.execute_tool(
            "hashtag_generator",
            topic=topic,
            platform=platform,
            count=30
        )

        hashtags_data = hashtag_result.data if hashtag_result.success else {}

        # Generate caption
        caption = self._generate_caption(idea, length, platform)

        # Add hashtags
        selected_hashtags = self._select_hashtags(hashtags_data)
        full_caption = f"{caption}\n\n{' '.join(selected_hashtags)}"

        # Validate
        validation_result = await self.execute_tool(
            "content_validator",
            content=full_caption,
            content_type="caption",
            min_score=70
        )

        return {
            "caption": caption,
            "hashtags": selected_hashtags,
            "full_caption": full_caption,
            "validation": validation_result.data if validation_result.success else {},
            "metadata": {
                "length": length,
                "platform": platform,
                "char_count": len(full_caption)
            }
        }

    def _generate_caption(self, idea: Dict, length: str, platform: str) -> str:
        """Generate caption text"""
        title = idea.get("title", "Content")
        hook = idea.get("hook", "Check this out!")
        description = idea.get("description", "")

        if length == "short":
            caption = f"""{hook}

{description}

Save this and follow for more! """
        elif length == "long":
            caption = f"""{hook}

{description}

Here's what I learned:
 Key insight #1
 Key insight #2
 Key insight #3

This completely changed my perspective on {title.lower()}.

What's your experience with this? Drop a comment below!

Follow @youraccount for more content like this.

Save this for later! """
        else:  # medium
            caption = f"""{hook}

{description}

If you found this helpful:
 Save for later
 Share with someone who needs this
 Follow for more tips!

What would you add? Comment below! """

        return caption.strip()

    def _select_hashtags(self, hashtags_data: Dict) -> list:
        """Select optimal hashtag mix"""
        if not hashtags_data or "all" not in hashtags_data:
            return []

        all_hashtags = hashtags_data.get("all", [])

        # Select mix: 3 high, 7 medium, 15 niche
        high = [h["tag"] for h in all_hashtags if h.get("volume") == "high"][:3]
        medium = [h["tag"] for h in all_hashtags if h.get("volume") == "medium"][:7]
        niche = [h["tag"] for h in all_hashtags if h.get("volume") == "niche"][:15]

        return high + medium + niche
