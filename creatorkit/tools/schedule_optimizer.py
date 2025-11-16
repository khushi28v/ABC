"""
Schedule Optimizer Tool
Optimizes posting schedule based on audience and platform
"""

from datetime import datetime, timedelta
from typing import List, Dict
import random

from creatorkit.core.tool import Tool, ToolResult


class ScheduleOptimizerTool(Tool):
    """
    Optimizes posting schedule for maximum engagement

    In production: Would analyze audience insights and historical data
    """

    def __init__(self):
        super().__init__(
            name="schedule_optimizer",
            description="Optimize posting schedule for maximum engagement"
        )

    async def execute(self, **kwargs) -> ToolResult:
        """
        Generate optimized posting schedule

        Args:
            content_count: Number of content pieces
            days: Number of days to schedule over (default: 7)
            platform: Target platform (optional)
            timezone: User timezone (default: UTC)

        Returns:
            ToolResult with schedule
        """
        error = self.validate_params(["content_count"], kwargs)
        if error:
            return ToolResult(success=False, error=error)

        content_count = kwargs["content_count"]
        days = kwargs.get("days", 7)
        platform = kwargs.get("platform", "instagram")
        timezone = kwargs.get("timezone", "UTC")

        self.logger.info(
            "optimizing_schedule",
            content_count=content_count,
            days=days
        )

        try:
            schedule = self._generate_schedule(
                content_count,
                days,
                platform,
                timezone
            )

            return ToolResult(
                success=True,
                data=schedule,
                metadata={
                    "content_count": content_count,
                    "days": days,
                    "platform": platform,
                }
            )

        except Exception as e:
            return ToolResult(success=False, error=str(e))

    def _generate_schedule(
        self,
        content_count: int,
        days: int,
        platform: str,
        timezone: str
    ) -> Dict[str, any]:
        """Generate optimized posting schedule"""

        # Best times by platform
        platform_times = {
            "instagram": ["09:00", "13:00", "19:00"],
            "tiktok": ["07:00", "16:00", "20:00"],
            "youtube": ["14:00", "17:00", "20:00"],
            "linkedin": ["08:00", "12:00", "17:00"],
            "twitter": ["09:00", "12:00", "18:00"],
        }

        best_times = platform_times.get(platform.lower(), ["09:00", "14:00", "19:00"])

        # Generate schedule
        schedule_items = []
        start_date = datetime.now()

        posts_per_day = max(1, content_count // days)
        remaining = content_count

        for day_offset in range(days):
            if remaining <= 0:
                break

            current_date = start_date + timedelta(days=day_offset)
            day_name = current_date.strftime("%A")

            # Weekend adjustment
            if day_name in ["Saturday", "Sunday"]:
                posts_today = min(remaining, max(1, posts_per_day - 1))
            else:
                posts_today = min(remaining, posts_per_day)

            # Assign times for this day
            times_today = random.sample(
                best_times,
                min(posts_today, len(best_times))
            )

            for i, time_str in enumerate(times_today):
                if remaining <= 0:
                    break

                schedule_items.append({
                    "date": current_date.strftime("%Y-%m-%d"),
                    "day": day_name,
                    "time": time_str,
                    "datetime": f"{current_date.strftime('%Y-%m-%d')} {time_str}",
                    "slot": i + 1,
                    "engagement_prediction": random.choice(["high", "medium", "high"]),
                })

                remaining -= 1

        # Best days
        best_days = {
            "instagram": ["Monday", "Wednesday", "Friday"],
            "tiktok": ["Tuesday", "Thursday", "Sunday"],
            "youtube": ["Wednesday", "Friday", "Saturday"],
            "linkedin": ["Tuesday", "Wednesday", "Thursday"],
        }

        return {
            "schedule": schedule_items,
            "best_days": best_days.get(platform.lower(), ["Monday", "Wednesday", "Friday"]),
            "best_times": best_times,
            "posting_frequency": f"{posts_per_day} posts/day",
            "total_posts": len(schedule_items),
            "timezone": timezone,
            "recommendations": [
                f"Post consistently at the same times",
                f"Avoid posting on {random.choice(['late nights', 'early mornings'])}",
                f"Engage with audience within 1 hour of posting",
                f"Use analytics to refine schedule over time",
            ]
        }
