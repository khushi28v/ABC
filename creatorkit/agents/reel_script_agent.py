"""
Reel Script Agent
Generates engaging video scripts optimized for short-form content
"""

from typing import Dict, Any
from creatorkit.core.agent import Agent, AgentConfig
from creatorkit.tools import ContentValidatorTool


class ReelScriptAgent(Agent):
    """
    Generates reel/short video scripts

    Features:
    - Hook-focused opening
    - Structured flow
    - Timing cues
    - CTA integration
    """

    def __init__(self, llm_client=None, memory=None):
        config = AgentConfig(
            name="ReelScriptAgent",
            description="Generates engaging scripts for reels and short videos",
            model="gpt-4-turbo-preview",
            temperature=0.75,
            max_tokens=1500,
            tools=[ContentValidatorTool()],
            system_prompt=self._get_system_prompt()
        )
        super().__init__(config, memory, llm_client)

    def _get_system_prompt(self) -> str:
        return """You are an expert short-form video scriptwriter.

Key principles:
- Hook viewers in first 3 seconds
- Keep it concise (60-90 seconds max)
- Use pattern interrupts
- Include visual cues
- End with strong CTA

Format:
[HOOK] (0-3s)
[BODY] (structured points)
[CTA] (last 5s)

Include timing cues and scene suggestions.
"""

    async def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate reel script

        Args:
            input_data: {
                "idea": Dict (from ContentIdeasAgent),
                "duration": int (seconds, default: 60),
                "style": str (default: "educational")
            }

        Returns:
            {
                "script": str,
                "validation": Dict,
                "timing": Dict
            }
        """
        idea = input_data["idea"]
        duration = input_data.get("duration", 60)
        style = input_data.get("style", "educational")

        self.logger.info("generating_script", idea_title=idea.get("title"))

        # Generate script
        script = self._generate_script(idea, duration, style)

        # Validate
        validation_result = await self.execute_tool(
            "content_validator",
            content=script,
            content_type="reel_script",
            min_score=70
        )

        return {
            "script": script,
            "validation": validation_result.data if validation_result.success else {},
            "timing": self._calculate_timing(script, duration),
            "metadata": {
                "idea_title": idea.get("title"),
                "duration": duration,
                "style": style
            }
        }

    def _generate_script(self, idea: Dict, duration: int, style: str) -> str:
        """Generate script based on idea"""
        title = idea.get("title", "Content")
        hook = idea.get("hook", "Check this out!")
        description = idea.get("description", "")

        script = f"""[HOOK - 0:00-0:03]
{hook}

[INTRO - 0:03-0:10]
In this video, I'm breaking down {title.lower()}.

[MAIN CONTENT - 0:10-0:50]
"""

        # Add content points based on type
        if style == "educational":
            script += f"""Point 1: {description}
[Visual: Show example]

Point 2: Here's what most people get wrong...
[Visual: Common mistake illustration]

Point 3: The right way to do it...
[Visual: Correct method demonstration]

Point 4: Pro tip you need to know
[Visual: Advanced technique]
"""
        elif style == "entertaining":
            script += f"""*Story setup*
So here's what happened...

*Build tension*
And then I realized...

*Payoff*
Which completely changed everything!
[Visual: Before/After or reaction]
"""
        else:  # inspirational
            script += f"""I used to struggle with this too.

But once I learned {description.lower()}...

Everything changed.

Here's what I discovered...
[Visual: Transformation journey]
"""

        script += f"""
[CTA - 0:50-{duration}s]
If this helped you, save this for later and follow for more!

Want more tips? Comment "YES" below!

[End screen with call-to-action]
"""

        return script

    def _calculate_timing(self, script: str, duration: int) -> Dict[str, Any]:
        """Calculate timing breakdown"""
        sections = []
        lines = script.split("\n")

        for line in lines:
            if line.startswith("[") and "-" in line:
                sections.append(line.strip("[]"))

        return {
            "total_duration": duration,
            "sections": sections,
            "estimated_words": len(script.split()),
            "estimated_speaking_pace": "moderate (150 wpm)"
        }
