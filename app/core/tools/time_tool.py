"""
Time tool for getting current time and date information
"""
from datetime import datetime
from typing import Dict, Any
from .base import SimpleTool


class TimeTool(SimpleTool):
    """Tool for getting current time and date"""

    def __init__(self):
        super().__init__(
            name="get_time",
            description="Get current date and time information including timestamp and day of week"
        )

    async def execute(self, **kwargs) -> Dict[str, Any]:
        """Get current time and date information"""
        try:
            now = datetime.now()
            return {
                "success": True,
                "current_time": now.strftime("%Y-%m-%d %H:%M:%S"),
                "timestamp": now.timestamp(),
                "day_of_week": now.strftime("%A"),
                "date": now.strftime("%Y-%m-%d"),
                "time": now.strftime("%H:%M:%S"),
                "timezone": str(now.astimezone().tzinfo)
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }