"""
Carousel Agent
Generates carousel post slides
"""

from typing import Dict, Any, List
from creatorkit.core.agent import Agent, AgentConfig


class CarouselAgent(Agent):
    """Generates structured carousel slides"""

    def __init__(self, llm_client=None, memory=None):
        config = AgentConfig(
            name="CarouselAgent",
            description="Generates carousel post slides with structured content",
            model="gpt-4-turbo-preview",
            temperature=0.7,
            max_tokens=1500,
        )
        super().__init__(config, memory, llm_client)

    async def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate carousel slides

        Args:
            input_data: {
                "idea": Dict,
                "slide_count": int (default: 10)
            }

        Returns:
            {
                "slides": List[Dict],
                "metadata": Dict
            }
        """
        idea = input_data["idea"]
        slide_count = input_data.get("slide_count", 10)

        self.logger.info("generating_carousel", slide_count=slide_count)

        slides = self._generate_slides(idea, slide_count)

        return {
            "slides": slides,
            "metadata": {
                "slide_count": len(slides),
                "idea_title": idea.get("title")
            }
        }

    def _generate_slides(self, idea: Dict, slide_count: int) -> List[Dict]:
        """Generate carousel slides"""
        title = idea.get("title", "Content")
        description = idea.get("description", "")

        slides = [
            {
                "slide_number": 1,
                "type": "cover",
                "title": title,
                "subtitle": "Swipe to learn more ",
                "design_notes": "Bold, eye-catching typography. Use brand colors."
            },
            {
                "slide_number": 2,
                "type": "intro",
                "title": "Why This Matters",
                "content": [description],
                "design_notes": "Clean layout with main point highlighted"
            }
        ]

        # Content slides
        for i in range(3, slide_count):
            slides.append({
                "slide_number": i,
                "type": "content",
                "title": f"Point #{i-1}",
                "content": [
                    f"Main idea for point {i-1}",
                    f"Supporting detail",
                    f"Example or tip"
                ],
                "design_notes": "Use icons or simple illustrations"
            })

        # CTA slide
        slides.append({
            "slide_number": slide_count,
            "type": "cta",
            "title": "Ready to Take Action?",
            "content": [
                "Follow for more tips",
                "Save this for later",
                "Share with someone who needs this"
            ],
            "design_notes": "Strong contrasting background, clear buttons"
        })

        return slides
