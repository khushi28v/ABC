"""Posting Schedule Generation Agent"""

from typing import Dict, Any, List
from datetime import datetime, timedelta
from ..core import BaseAgent


class SchedulerAgent(BaseAgent):
    """Generates optimized posting schedules"""
    
    def __init__(self):
        super().__init__(
            name="scheduler_agent",
            description="Generates optimized posting schedules based on best practices"
        )
    
    def _execute(self, input_data: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Generate posting schedule"""
        
        content_count = input_data.get("content_count", 7)
        platform = input_data.get("platform", "instagram")
        start_date = input_data.get("start_date", datetime.now())
        
        if isinstance(start_date, str):
            start_date = datetime.fromisoformat(start_date)
        
        self.logger.info(f"Generating schedule for {content_count} posts on {platform}")
        
        schedule = self._generate_schedule(content_count, platform, start_date)
        
        return {
            "platform": platform,
            "content_count": content_count,
            "start_date": start_date.isoformat(),
            "schedule": schedule,
            "total_days": len(set(item["date"] for item in schedule))
        }
    
    def _generate_schedule(self, count: int, platform: str, start_date: datetime) -> List[Dict[str, Any]]:
        """Generate optimized schedule"""
        
        # Platform-specific best posting times
        best_times = {
            "instagram": [
                {"day": "Monday", "times": ["09:00", "12:00", "19:00"]},
                {"day": "Tuesday", "times": ["09:00", "12:00", "19:00"]},
                {"day": "Wednesday", "times": ["09:00", "11:00", "19:00"]},
                {"day": "Thursday", "times": ["09:00", "12:00", "19:00"]},
                {"day": "Friday", "times": ["09:00", "13:00", "17:00"]},
                {"day": "Saturday", "times": ["11:00", "14:00", "20:00"]},
                {"day": "Sunday", "times": ["10:00", "13:00", "19:00"]}
            ],
            "tiktok": [
                {"day": "Monday", "times": ["06:00", "10:00", "22:00"]},
                {"day": "Tuesday", "times": ["02:00", "09:00", "22:00"]},
                {"day": "Wednesday", "times": ["07:00", "09:00", "23:00"]},
                {"day": "Thursday", "times": ["09:00", "12:00", "19:00"]},
                {"day": "Friday", "times": ["05:00", "13:00", "16:00"]},
                {"day": "Saturday", "times": ["11:00", "19:00", "20:00"]},
                {"day": "Sunday", "times": ["07:00", "16:00", "20:00"]}
            ],
            "youtube": [
                {"day": "Monday", "times": ["14:00", "17:00"]},
                {"day": "Tuesday", "times": ["14:00", "17:00"]},
                {"day": "Wednesday", "times": ["14:00", "17:00"]},
                {"day": "Thursday", "times": ["14:00", "17:00"]},
                {"day": "Friday", "times": ["12:00", "15:00"]},
                {"day": "Saturday", "times": ["09:00", "11:00"]},
                {"day": "Sunday", "times": ["09:00", "11:00"]}
            ]
        }
        
        times = best_times.get(platform, best_times["instagram"])
        
        schedule = []
        current_date = start_date
        posts_scheduled = 0
        
        while posts_scheduled < count:
            day_name = current_date.strftime("%A")
            day_times = next((d["times"] for d in times if d["day"] == day_name), ["12:00"])
            
            for time_str in day_times:
                if posts_scheduled >= count:
                    break
                
                schedule.append({
                    "post_number": posts_scheduled + 1,
                    "date": current_date.strftime("%Y-%m-%d"),
                    "day": day_name,
                    "time": time_str,
                    "datetime": f"{current_date.strftime('%Y-%m-%d')} {time_str}",
                    "engagement_score": self._calculate_engagement_score(day_name, time_str, platform),
                    "notes": self._generate_scheduling_notes(day_name, time_str, platform)
                })
                
                posts_scheduled += 1
            
            current_date += timedelta(days=1)
        
        return schedule
    
    def _calculate_engagement_score(self, day: str, time: str, platform: str) -> int:
        """Calculate expected engagement score (0-100)"""
        
        # Base scores by day
        day_scores = {
            "Monday": 75,
            "Tuesday": 80,
            "Wednesday": 85,
            "Thursday": 80,
            "Friday": 70,
            "Saturday": 65,
            "Sunday": 70
        }
        
        base_score = day_scores.get(day, 70)
        
        # Time modifiers
        hour = int(time.split(":")[0])
        
        if 9 <= hour <= 11:  # Morning peak
            base_score += 10
        elif 12 <= hour <= 14:  # Lunch peak
            base_score += 15
        elif 17 <= hour <= 20:  # Evening peak
            base_score += 20
        elif 21 <= hour <= 23:  # Night
            base_score += 5
        
        return min(100, base_score)
    
    def _generate_scheduling_notes(self, day: str, time: str, platform: str) -> str:
        """Generate notes for scheduled post"""
        
        hour = int(time.split(":")[0])
        
        if 6 <= hour <= 9:
            return "Morning audience - focus on motivational/educational content"
        elif 12 <= hour <= 14:
            return "Lunch break - quick, engaging content performs well"
        elif 17 <= hour <= 20:
            return "Peak engagement time - ideal for important posts"
        elif 21 <= hour <= 23:
            return "Night scrollers - entertainment content works best"
        else:
            return "Off-peak time - experimental content"
