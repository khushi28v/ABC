"""Carousel Slide Generation Agent"""

from typing import Dict, Any, List
from ..core import BaseAgent


class CarouselAgent(BaseAgent):
    """Generates carousel slide content"""
    
    def __init__(self):
        super().__init__(
            name="carousel_agent",
            description="Generates structured carousel slide content"
        )
    
    def _execute(self, input_data: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Generate carousel slides"""
        
        idea = input_data.get("idea", {})
        slide_count = input_data.get("slide_count", 5)
        
        title = idea.get("title", "Untitled")
        content_type = idea.get("type", "general")
        
        self.logger.info(f"Generating {slide_count} carousel slides for: {title}")
        
        slides = self._generate_slides(title, content_type, slide_count)
        
        return {
            "title": title,
            "slides": slides,
            "slide_count": len(slides)
        }
    
    def _generate_slides(self, title: str, content_type: str, count: int) -> List[Dict[str, Any]]:
        """Generate slide content"""
        
        slides = []
        
        # Slide 1: Cover
        slides.append({
            "slide_number": 1,
            "type": "cover",
            "title": title,
            "subtitle": "Swipe to learn more →",
            "design_notes": "Bold title, eye-catching background, minimal text"
        })
        
        # Content slides
        if content_type == "educational":
            content_slides = [
                {
                    "title": "What You Need to Know",
                    "content": "Understanding the fundamentals is crucial. Here's what makes this topic important and why you should care about it."
                },
                {
                    "title": "Key Concept #1",
                    "content": "This is the foundation. Everything else builds on this core principle. Master this first."
                },
                {
                    "title": "Key Concept #2",
                    "content": "Now that you understand the basics, here's the next level. This is where it gets interesting."
                },
                {
                    "title": "Key Concept #3",
                    "content": "This is the advanced technique that separates beginners from experts. Pay close attention here."
                },
                {
                    "title": "Putting It All Together",
                    "content": "Here's how all these concepts work together in practice. This is the big picture view."
                }
            ]
        elif content_type == "tips":
            content_slides = [
                {
                    "title": "Tip #1",
                    "content": "Start with this simple change. It's easy to implement and you'll see results immediately."
                },
                {
                    "title": "Tip #2",
                    "content": "This is the mistake everyone makes. Avoid it by doing this instead."
                },
                {
                    "title": "Tip #3",
                    "content": "Here's a pro technique that will take you to the next level. Most people don't know this."
                },
                {
                    "title": "Tip #4",
                    "content": "Consistency is key. Here's how to make this a sustainable habit."
                },
                {
                    "title": "Bonus Tip",
                    "content": "One more thing that will make all the difference. Don't skip this!"
                }
            ]
        else:
            content_slides = [
                {
                    "title": "Point #1",
                    "content": "This is the first thing you need to understand. It sets the stage for everything else."
                },
                {
                    "title": "Point #2",
                    "content": "Building on that foundation, here's the next important aspect to consider."
                },
                {
                    "title": "Point #3",
                    "content": "Now we're getting into the really valuable information. This is where it clicks."
                },
                {
                    "title": "Point #4",
                    "content": "Here's how to apply this in real life. Practical examples make all the difference."
                },
                {
                    "title": "Final Thoughts",
                    "content": "Remember these key takeaways. They'll serve you well going forward."
                }
            ]
        
        # Add content slides
        for i, slide_content in enumerate(content_slides[:count-2], start=2):
            slides.append({
                "slide_number": i,
                "type": "content",
                "title": slide_content["title"],
                "content": slide_content["content"],
                "design_notes": "Clear hierarchy, readable font, supporting visual"
            })
        
        # Last slide: CTA
        slides.append({
            "slide_number": len(slides) + 1,
            "type": "cta",
            "title": "Want More?",
            "content": "Follow @yourhandle for more content like this!\n\n💬 Comment your thoughts\n❤️ Save for later\n🔄 Share with friends",
            "design_notes": "Strong call-to-action, social proof elements, engagement prompts"
        })
        
        return slides[:count]
