"""
Scheduler Agent
Creates posting schedule and asset checklist
"""

from typing import Dict, Any, List
from creatorkit.core.agent import Agent, AgentConfig
from creatorkit.tools import ScheduleOptimizerTool


class SchedulerAgent(Agent):
    """Generates posting schedule and asset production checklist"""

    def __init__(self, llm_client=None, memory=None):
        config = AgentConfig(
            name="SchedulerAgent",
            description="Creates posting schedule and tracks required assets",
            model="gpt-4-turbo-preview",
            temperature=0.6,
            max_tokens=2000,
            tools=[ScheduleOptimizerTool()],
        )
        super().__init__(config, memory, llm_client)

    async def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate schedule and checklist

        Args:
            input_data: {
                "ideas": List[Dict],
                "days": int (default: 7),
                "platform": str
            }

        Returns:
            {
                "schedule": Dict,
                "asset_checklist": List[Dict]
            }
        """
        ideas = input_data["ideas"]
        days = input_data.get("days", 7)
        platform = input_data.get("platform", "instagram")

        self.logger.info("creating_schedule", ideas_count=len(ideas), days=days)

        # Generate schedule
        schedule_result = await self.execute_tool(
            "schedule_optimizer",
            content_count=len(ideas),
            days=days,
            platform=platform
        )

        schedule = schedule_result.data if schedule_result.success else {}

        # Map ideas to schedule slots
        mapped_schedule = self._map_ideas_to_schedule(ideas, schedule)

        # Generate asset checklist
        asset_checklist = self._generate_asset_checklist(ideas, mapped_schedule)

        return {
            "schedule": mapped_schedule,
            "asset_checklist": asset_checklist,
            "summary": {
                "total_posts": len(ideas),
                "total_days": days,
                "platform": platform,
                "total_assets_needed": len(asset_checklist)
            }
        }

    def _map_ideas_to_schedule(self, ideas: List[Dict], schedule: Dict) -> Dict:
        """Map content ideas to schedule slots"""
        schedule_items = schedule.get("schedule", [])

        mapped = []
        for i, (idea, slot) in enumerate(zip(ideas, schedule_items)):
            mapped.append({
                **slot,
                "content_id": idea.get("id"),
                "content_title": idea.get("title"),
                "content_type": idea.get("type"),
                "content_format": idea.get("format"),
            })

        return {
            "schedule_items": mapped,
            "best_days": schedule.get("best_days", []),
            "best_times": schedule.get("best_times", []),
            "recommendations": schedule.get("recommendations", [])
        }

    def _generate_asset_checklist(
        self,
        ideas: List[Dict],
        schedule: Dict
    ) -> List[Dict]:
        """Generate production checklist for all assets"""

        checklist = []

        for item in schedule.get("schedule_items", []):
            content_type = item.get("content_type")
            content_format = item.get("content_format")
            content_title = item.get("content_title")

            # Determine required assets
            assets = []

            if content_format in ["tutorial", "vlog", "story"]:
                assets.extend([
                    "Film video footage",
                    "Record voiceover/audio",
                    "Edit video",
                    "Create thumbnail",
                    "Write caption",
                    "Generate hashtags"
                ])
            elif content_format == "carousel":
                assets.extend([
                    "Design all slides",
                    "Write copy for each slide",
                    "Create cover slide",
                    "Write caption",
                    "Generate hashtags"
                ])
            elif content_format in ["quick_tips", "listicle"]:
                assets.extend([
                    "Film short clips",
                    "Add text overlays",
                    "Create thumbnail",
                    "Write caption",
                    "Generate hashtags"
                ])
            else:
                assets.extend([
                    "Create visual content",
                    "Write caption",
                    "Generate hashtags"
                ])

            checklist.append({
                "content_id": item.get("content_id"),
                "title": content_title,
                "scheduled_date": item.get("date"),
                "scheduled_time": item.get("time"),
                "format": content_format,
                "required_assets": assets,
                "status": "not_started",
                "priority": item.get("engagement_prediction", "medium")
            })

        return checklist
