"""Thumbnail Concept Generation Agent"""

from typing import Dict, Any
from ..core import BaseAgent


class ThumbnailAgent(BaseAgent):
    """Generates thumbnail design concepts"""
    
    def __init__(self):
        super().__init__(
            name="thumbnail_agent",
            description="Generates thumbnail design concepts and specifications"
        )
    
    def _execute(self, input_data: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Generate thumbnail concept"""
        
        idea = input_data.get("idea", {})
        platform = input_data.get("platform", "instagram")
        
        title = idea.get("title", "Untitled")
        content_type = idea.get("type", "general")
        
        self.logger.info(f"Generating thumbnail concept for: {title}")
        
        concept = self._generate_concept(title, content_type, platform)
        
        return concept
    
    def _generate_concept(self, title: str, content_type: str, platform: str) -> Dict[str, Any]:
        """Generate thumbnail design concept"""
        
        # Platform-specific dimensions
        dimensions = {
            "instagram": {"width": 1080, "height": 1080, "ratio": "1:1"},
            "youtube": {"width": 1280, "height": 720, "ratio": "16:9"},
            "tiktok": {"width": 1080, "height": 1920, "ratio": "9:16"},
            "twitter": {"width": 1200, "height": 675, "ratio": "16:9"}
        }
        
        dim = dimensions.get(platform, dimensions["instagram"])
        
        # Color schemes based on content type
        color_schemes = {
            "educational": {
                "primary": "#3B82F6",  # Blue
                "secondary": "#1E40AF",
                "accent": "#FBBF24",  # Yellow
                "background": "#F3F4F6"
            },
            "tutorial": {
                "primary": "#10B981",  # Green
                "secondary": "#059669",
                "accent": "#FFFFFF",
                "background": "#1F2937"
            },
            "behind_the_scenes": {
                "primary": "#8B5CF6",  # Purple
                "secondary": "#6D28D9",
                "accent": "#F59E0B",
                "background": "#111827"
            },
            "tips": {
                "primary": "#EF4444",  # Red
                "secondary": "#DC2626",
                "accent": "#FBBF24",
                "background": "#FFFFFF"
            },
            "transformation": {
                "primary": "#EC4899",  # Pink
                "secondary": "#DB2777",
                "accent": "#8B5CF6",
                "background": "#1F2937"
            }
        }
        
        colors = color_schemes.get(content_type, color_schemes["educational"])
        
        # Generate concept
        concept = {
            "title": title,
            "platform": platform,
            "dimensions": dim,
            "color_scheme": colors,
            "layout": {
                "style": "bold_text_with_image",
                "text_position": "center" if platform == "instagram" else "left",
                "image_treatment": "background_blur" if content_type == "behind_the_scenes" else "split_screen"
            },
            "typography": {
                "headline_font": "Montserrat Bold",
                "headline_size": "72px" if platform == "youtube" else "48px",
                "subheadline_font": "Open Sans",
                "subheadline_size": "36px" if platform == "youtube" else "24px"
            },
            "elements": [
                {
                    "type": "headline",
                    "text": self._extract_headline(title),
                    "position": "center",
                    "color": colors["primary"]
                },
                {
                    "type": "subheadline",
                    "text": self._generate_subheadline(content_type),
                    "position": "below_headline",
                    "color": colors["accent"]
                },
                {
                    "type": "visual",
                    "description": self._generate_visual_description(content_type),
                    "position": "background" if content_type == "behind_the_scenes" else "right_side"
                },
                {
                    "type": "branding",
                    "text": "@yourhandle",
                    "position": "bottom_right",
                    "size": "small"
                }
            ],
            "design_notes": self._generate_design_notes(content_type)
        }
        
        return concept
    
    def _extract_headline(self, title: str) -> str:
        """Extract punchy headline from title"""
        
        # Simplify title for thumbnail
        words = title.split()
        if len(words) <= 4:
            return title.upper()
        
        # Take first few words
        return " ".join(words[:4]).upper() + "..."
    
    def _generate_subheadline(self, content_type: str) -> str:
        """Generate subheadline based on content type"""
        
        subheadlines = {
            "educational": "Learn the Essentials",
            "tutorial": "Step-by-Step Guide",
            "behind_the_scenes": "Exclusive Look",
            "tips": "Pro Tips Inside",
            "transformation": "Amazing Results",
            "lifestyle": "Follow Along",
            "recommendation": "Must-Have Tools",
            "opinion": "My Take",
            "challenge": "Can You Do It?"
        }
        
        return subheadlines.get(content_type, "Watch Now")
    
    def _generate_visual_description(self, content_type: str) -> str:
        """Generate description of visual elements"""
        
        descriptions = {
            "educational": "Clean infographic-style visuals with icons representing key concepts",
            "tutorial": "Split-screen showing before/after or step-by-step progression",
            "behind_the_scenes": "Authentic, candid photo with slight blur for text overlay",
            "tips": "Bold numbered list or checklist visual with checkmarks",
            "transformation": "Dramatic before/after comparison with arrow or vs. element",
            "lifestyle": "Lifestyle photo showing personality and authenticity",
            "recommendation": "Product/tool images arranged in grid or showcase layout",
            "opinion": "Portrait-style image with thought bubble or quote element",
            "challenge": "Action shot with dynamic energy and movement"
        }
        
        return descriptions.get(content_type, "Eye-catching visual relevant to content")
    
    def _generate_design_notes(self, content_type: str) -> str:
        """Generate design implementation notes"""
        
        return (
            f"Design should be bold and eye-catching for {content_type} content. "
            f"Ensure high contrast between text and background for readability. "
            f"Use the color scheme consistently. Keep text minimal and impactful. "
            f"Visual should support but not overwhelm the message. "
            f"Test thumbnail at small sizes to ensure it's still readable."
        )
