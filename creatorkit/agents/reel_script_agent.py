"""Reel Script Generation Agent"""

from typing import Dict, Any
from ..core import BaseAgent


class ReelScriptAgent(BaseAgent):
    """Generates engaging reel scripts"""
    
    def __init__(self):
        super().__init__(
            name="reel_script_agent",
            description="Generates engaging video scripts for reels"
        )
    
    def _execute(self, input_data: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Generate reel script"""
        
        idea = input_data.get("idea", {})
        duration = input_data.get("duration", 60)  # seconds
        
        title = idea.get("title", "Untitled")
        hook = idea.get("hook", "Check this out!")
        content_type = idea.get("type", "general")
        
        self.logger.info(f"Generating reel script: {title}")
        
        script = self._generate_script(title, hook, content_type, duration)
        
        return {
            "title": title,
            "duration": duration,
            "script": script,
            "word_count": len(script.split())
        }
    
    def _generate_script(self, title: str, hook: str, content_type: str, duration: int) -> str:
        """Generate script content"""
        
        # Script structure
        script_parts = []
        
        # Hook (0-3 seconds)
        script_parts.append(f"[HOOK - 0-3s]\n{hook}\n")
        
        # Introduction (3-10 seconds)
        script_parts.append(
            f"[INTRO - 3-10s]\n"
            f"Hey everyone! Today we're talking about {title.lower()}. "
            f"This is something you definitely need to know!\n"
        )
        
        # Main content (10-50 seconds)
        if content_type == "tutorial":
            script_parts.append(
                f"[MAIN CONTENT - 10-50s]\n"
                f"Let me show you exactly how to do this step by step.\n\n"
                f"First, you'll want to start by understanding the basics. "
                f"This is crucial because it sets the foundation for everything else.\n\n"
                f"Next, focus on the key techniques. Practice makes perfect here. "
                f"Don't worry if it doesn't work perfectly the first time.\n\n"
                f"Finally, put it all together. You'll be amazed at the results!\n"
            )
        elif content_type == "educational":
            script_parts.append(
                f"[MAIN CONTENT - 10-50s]\n"
                f"Here are the most important things you need to know:\n\n"
                f"Number one: This is the foundation. Everything builds on this.\n\n"
                f"Number two: This is where most people get confused. Let me clarify.\n\n"
                f"Number three: This is the game-changer. Once you understand this, everything clicks.\n"
            )
        elif content_type == "behind_the_scenes":
            script_parts.append(
                f"[MAIN CONTENT - 10-50s]\n"
                f"Let me take you behind the scenes of my process.\n\n"
                f"This is where the magic happens. Most people don't see this part.\n\n"
                f"Here's what goes into making this work. It's more complex than you might think!\n\n"
                f"And this is the final result. Pretty cool, right?\n"
            )
        else:
            script_parts.append(
                f"[MAIN CONTENT - 10-50s]\n"
                f"Let me break this down for you in a way that's easy to understand.\n\n"
                f"The key thing to remember is that this takes practice and patience. "
                f"Don't expect overnight results.\n\n"
                f"But when you get it right, the results speak for themselves. "
                f"Trust the process and keep going!\n"
            )
        
        # Call to action (50-60 seconds)
        script_parts.append(
            f"[CTA - 50-60s]\n"
            f"If you found this helpful, make sure to follow for more content like this! "
            f"Drop a comment below with your thoughts, and share this with someone who needs to see it. "
            f"See you in the next one!\n"
        )
        
        return "\n".join(script_parts)
