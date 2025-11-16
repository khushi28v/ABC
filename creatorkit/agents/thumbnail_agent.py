"""
Thumbnail Agent
Generates thumbnail concepts and design specs
"""

from typing import Dict, Any, List
from creatorkit.core.agent import Agent, AgentConfig


class ThumbnailAgent(Agent):
    """Generates thumbnail concepts for video content"""

    def __init__(self, llm_client=None, memory=None):
        config = AgentConfig(
            name="ThumbnailAgent",
            description="Generates thumbnail concepts with design specifications",
            model="gpt-4-turbo-preview",
            temperature=0.8,
            max_tokens=1000,
        )
        super().__init__(config, memory, llm_client)

    async def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate thumbnail concepts

        Args:
            input_data: {
                "idea": Dict,
                "variant_count": int (default: 3)
            }

        Returns:
            {
                "concepts": List[Dict],
                "design_guidelines": Dict
            }
        """
        idea = input_data["idea"]
        variant_count = input_data.get("variant_count", 3)

        self.logger.info("generating_thumbnails", variant_count=variant_count)

        concepts = self._generate_concepts(idea, variant_count)
        guidelines = self._get_design_guidelines()

        return {
            "concepts": concepts,
            "design_guidelines": guidelines,
            "metadata": {
                "idea_title": idea.get("title"),
                "concept_count": len(concepts)
            }
        }

    def _generate_concepts(self, idea: Dict, count: int) -> List[Dict]:
        """Generate thumbnail concepts"""
        title = idea.get("title", "Content")

        concepts = []

        # Concept 1: Text-heavy
        concepts.append({
            "variant": 1,
            "style": "text_heavy",
            "main_text": self._extract_key_phrase(title),
            "supporting_text": "WATCH THIS",
            "visual_elements": ["Bold contrasting background", "Your face (if applicable)", "Arrow or pointer"],
            "color_scheme": "High contrast (Yellow on Dark Blue, or Red on Black)",
            "facial_expression": "Surprised or excited",
            "text_ratio": "60% of thumbnail"
        })

        # Concept 2: Visual-heavy
        concepts.append({
            "variant": 2,
            "style": "visual_heavy",
            "main_text": "Key number or stat from title",
            "supporting_text": None,
            "visual_elements": ["Large product/subject image", "Minimal text overlay", "Icon or badge"],
            "color_scheme": "Brand colors with white text",
            "facial_expression": "Confident or focused",
            "text_ratio": "30% of thumbnail"
        })

        # Concept 3: Balanced
        if count >= 3:
            concepts.append({
                "variant": 3,
                "style": "balanced",
                "main_text": self._extract_key_phrase(title),
                "supporting_text": "Step-by-step",
                "visual_elements": ["Split screen (Before/After)", "Medium text", "Subtle background"],
                "color_scheme": "Warm tones with black text",
                "facial_expression": "Friendly and approachable",
                "text_ratio": "45% of thumbnail"
            })

        return concepts[:count]

    def _extract_key_phrase(self, title: str) -> str:
        """Extract key phrase from title"""
        words = title.split()
        if len(words) <= 4:
            return title
        # Return first 4 words
        return " ".join(words[:4])

    def _get_design_guidelines(self) -> Dict:
        """Standard design guidelines"""
        return {
            "dimensions": "1280x720px (16:9 ratio)",
            "safe_zone": "Leave 10% margin on all sides",
            "font_size": "Minimum 60px for main text",
            "font_style": "Bold, sans-serif (Arial Black, Impact, Montserrat)",
            "image_quality": "High resolution, no pixelation",
            "color_contrast": "Minimum 4.5:1 ratio for readability",
            "mobile_optimization": "Test at small size - text must be readable",
            "branding": "Include small logo in corner if applicable"
        }
