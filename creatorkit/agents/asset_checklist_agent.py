"""Asset Checklist Generation Agent"""

from typing import Dict, Any, List
from ..core import BaseAgent


class AssetChecklistAgent(BaseAgent):
    """Generates comprehensive asset checklists for content production"""
    
    def __init__(self):
        super().__init__(
            name="asset_checklist_agent",
            description="Generates asset checklists for content production"
        )
    
    def _execute(self, input_data: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Generate asset checklist"""
        
        idea = input_data.get("idea", {})
        content_format = idea.get("format", "reel")
        platform = input_data.get("platform", "instagram")
        
        title = idea.get("title", "Untitled")
        
        self.logger.info(f"Generating asset checklist for: {title}")
        
        checklist = self._generate_checklist(title, content_format, platform)
        
        return {
            "title": title,
            "format": content_format,
            "platform": platform,
            "checklist": checklist,
            "total_items": sum(len(category["items"]) for category in checklist)
        }
    
    def _generate_checklist(self, title: str, content_format: str, platform: str) -> List[Dict[str, Any]]:
        """Generate comprehensive checklist"""
        
        checklist = []
        
        # Pre-production assets
        pre_production = {
            "category": "Pre-Production",
            "items": [
                {
                    "item": "Content brief/outline",
                    "description": "Detailed plan of what to create",
                    "priority": "high",
                    "completed": False
                },
                {
                    "item": "Script/talking points",
                    "description": "What you'll say in the content",
                    "priority": "high",
                    "completed": False
                },
                {
                    "item": "Shot list",
                    "description": "List of all shots/scenes needed",
                    "priority": "medium",
                    "completed": False
                },
                {
                    "item": "Location scouting",
                    "description": "Where you'll film/shoot",
                    "priority": "medium",
                    "completed": False
                },
                {
                    "item": "Props/materials list",
                    "description": "Physical items needed for content",
                    "priority": "medium",
                    "completed": False
                }
            ]
        }
        checklist.append(pre_production)
        
        # Production assets (format-specific)
        if content_format == "reel":
            production = {
                "category": "Production (Reel)",
                "items": [
                    {
                        "item": "Video footage (9:16 ratio)",
                        "description": "Vertical video clips for reel",
                        "priority": "high",
                        "completed": False
                    },
                    {
                        "item": "B-roll footage",
                        "description": "Supporting/cutaway shots",
                        "priority": "medium",
                        "completed": False
                    },
                    {
                        "item": "Audio recording",
                        "description": "Voiceover or dialogue",
                        "priority": "high",
                        "completed": False
                    },
                    {
                        "item": "Background music",
                        "description": "Trending or licensed music",
                        "priority": "high",
                        "completed": False
                    },
                    {
                        "item": "Text overlays",
                        "description": "On-screen text content",
                        "priority": "medium",
                        "completed": False
                    }
                ]
            }
        elif content_format == "carousel":
            production = {
                "category": "Production (Carousel)",
                "items": [
                    {
                        "item": "Slide designs (1080x1080)",
                        "description": "Individual slide graphics",
                        "priority": "high",
                        "completed": False
                    },
                    {
                        "item": "Cover slide",
                        "description": "Eye-catching first slide",
                        "priority": "high",
                        "completed": False
                    },
                    {
                        "item": "Content slides",
                        "description": "Main information slides",
                        "priority": "high",
                        "completed": False
                    },
                    {
                        "item": "CTA slide",
                        "description": "Final call-to-action slide",
                        "priority": "high",
                        "completed": False
                    },
                    {
                        "item": "Brand elements",
                        "description": "Logo, colors, fonts",
                        "priority": "medium",
                        "completed": False
                    }
                ]
            }
        else:
            production = {
                "category": "Production",
                "items": [
                    {
                        "item": "Main content asset",
                        "description": "Primary image or video",
                        "priority": "high",
                        "completed": False
                    },
                    {
                        "item": "Supporting visuals",
                        "description": "Additional images/graphics",
                        "priority": "medium",
                        "completed": False
                    }
                ]
            }
        checklist.append(production)
        
        # Post-production assets
        post_production = {
            "category": "Post-Production",
            "items": [
                {
                    "item": "Edited final content",
                    "description": "Fully edited and polished content",
                    "priority": "high",
                    "completed": False
                },
                {
                    "item": "Thumbnail/cover image",
                    "description": "Eye-catching preview image",
                    "priority": "high",
                    "completed": False
                },
                {
                    "item": "Caption text",
                    "description": "Written caption for post",
                    "priority": "high",
                    "completed": False
                },
                {
                    "item": "Hashtags",
                    "description": "Relevant hashtags (10-30)",
                    "priority": "high",
                    "completed": False
                },
                {
                    "item": "Alt text",
                    "description": "Accessibility description",
                    "priority": "low",
                    "completed": False
                }
            ]
        }
        checklist.append(post_production)
        
        # Publishing assets
        publishing = {
            "category": "Publishing",
            "items": [
                {
                    "item": "Platform-optimized file",
                    "description": f"Content formatted for {platform}",
                    "priority": "high",
                    "completed": False
                },
                {
                    "item": "Backup copy",
                    "description": "Saved copy of final content",
                    "priority": "medium",
                    "completed": False
                },
                {
                    "item": "Scheduling setup",
                    "description": "Content scheduled or ready to post",
                    "priority": "high",
                    "completed": False
                },
                {
                    "item": "Cross-platform versions",
                    "description": "Adapted for other platforms if needed",
                    "priority": "low",
                    "completed": False
                }
            ]
        }
        checklist.append(publishing)
        
        # Analytics setup
        analytics = {
            "category": "Analytics & Follow-up",
            "items": [
                {
                    "item": "Tracking links",
                    "description": "UTM parameters or tracking URLs",
                    "priority": "low",
                    "completed": False
                },
                {
                    "item": "Engagement monitoring plan",
                    "description": "How you'll track performance",
                    "priority": "medium",
                    "completed": False
                },
                {
                    "item": "Response templates",
                    "description": "Pre-written responses for comments",
                    "priority": "low",
                    "completed": False
                }
            ]
        }
        checklist.append(analytics)
        
        return checklist
