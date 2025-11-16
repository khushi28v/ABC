"""Caption and Hashtag Generation Agent"""

from typing import Dict, Any, List
from ..core import BaseAgent


class CaptionAgent(BaseAgent):
    """Generates captions and hashtags for social media posts"""
    
    def __init__(self):
        super().__init__(
            name="caption_agent",
            description="Generates engaging captions and relevant hashtags"
        )
    
    def _execute(self, input_data: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Generate caption and hashtags"""
        
        idea = input_data.get("idea", {})
        style = input_data.get("style", "casual")  # casual, professional, funny
        hashtag_count = input_data.get("hashtag_count", 10)
        
        title = idea.get("title", "Untitled")
        hook = idea.get("hook", "")
        content_type = idea.get("type", "general")
        
        self.logger.info(f"Generating caption for: {title}")
        
        caption = self._generate_caption(title, hook, content_type, style)
        hashtags = self._generate_hashtags(title, content_type, hashtag_count)
        
        return {
            "caption": caption,
            "hashtags": hashtags,
            "character_count": len(caption),
            "hashtag_count": len(hashtags)
        }
    
    def _generate_caption(self, title: str, hook: str, content_type: str, style: str) -> str:
        """Generate caption text"""
        
        caption_parts = []
        
        # Opening
        if style == "casual":
            caption_parts.append(f"✨ {hook}\n")
        elif style == "professional":
            caption_parts.append(f"📊 {title}\n")
        elif style == "funny":
            caption_parts.append(f"😂 {hook}\n")
        else:
            caption_parts.append(f"{hook}\n")
        
        # Main content
        if content_type == "educational":
            caption_parts.append(
                f"\nToday I'm sharing everything you need to know about this topic. "
                f"Swipe through to learn the key insights that will make a real difference! 📚\n"
            )
        elif content_type == "tutorial":
            caption_parts.append(
                f"\nFollow along with this step-by-step guide. "
                f"I've broken it down to make it super easy to follow! 🎯\n"
            )
        elif content_type == "behind_the_scenes":
            caption_parts.append(
                f"\nTaking you behind the scenes today! "
                f"This is what really goes into making it happen. 🎬\n"
            )
        else:
            caption_parts.append(
                f"\nHere's what you need to know about this. "
                f"I promise it's worth your time! 💡\n"
            )
        
        # Call to action
        caption_parts.append(
            f"\n💬 What do you think? Drop a comment below!\n"
            f"👉 Follow @yourhandle for more content like this\n"
            f"🔄 Share this with someone who needs to see it!\n"
        )
        
        return "".join(caption_parts)
    
    def _generate_hashtags(self, title: str, content_type: str, count: int) -> List[str]:
        """Generate relevant hashtags"""
        
        # Extract key words from title
        words = title.lower().split()
        topic_tags = [f"#{word}" for word in words if len(word) > 3][:3]
        
        # Content type specific hashtags
        type_hashtags = {
            "educational": ["#LearnWithMe", "#EducationalContent", "#KnowledgeSharing"],
            "tutorial": ["#Tutorial", "#HowTo", "#StepByStep"],
            "behind_the_scenes": ["#BehindTheScenes", "#BTS", "#ProcessVideo"],
            "tips": ["#Tips", "#ProTips", "#LifeHacks"],
            "transformation": ["#Transformation", "#BeforeAndAfter", "#Progress"],
            "lifestyle": ["#Lifestyle", "#DayInTheLife", "#Vlog"],
            "recommendation": ["#Recommendations", "#MustHave", "#Favorites"],
            "opinion": ["#Opinion", "#Thoughts", "#Perspective"],
            "challenge": ["#Challenge", "#TryThis", "#CanYouDoIt"]
        }
        
        # General popular hashtags
        general_hashtags = [
            "#ContentCreator",
            "#SocialMedia",
            "#Viral",
            "#Trending",
            "#Explore",
            "#ForYou",
            "#Reels",
            "#Instagram",
            "#ContentMarketing",
            "#DigitalCreator"
        ]
        
        # Combine hashtags
        hashtags = []
        hashtags.extend(topic_tags)
        hashtags.extend(type_hashtags.get(content_type, []))
        hashtags.extend(general_hashtags)
        
        # Remove duplicates and limit count
        unique_hashtags = list(dict.fromkeys(hashtags))
        return unique_hashtags[:count]
