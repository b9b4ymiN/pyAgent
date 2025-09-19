"""
Tool implementations for the AI agent
"""
import re
import logging
from datetime import datetime
from typing import Dict, Any, Optional, List
import httpx

logger = logging.getLogger(__name__)


class SimpleTool:
    """Base class for all tools"""

    def __init__(self, name: str):
        self.name = name

    async def execute(self, **kwargs) -> Dict[str, Any]:
        """Execute the tool with given parameters"""
        pass


class TimeTool(SimpleTool):
    """Tool for getting current time and date"""

    def __init__(self):
        super().__init__("get_time")

    async def execute(self, **kwargs) -> Dict[str, Any]:
        now = datetime.now()
        return {
            "current_time": now.strftime("%Y-%m-%d %H:%M:%S"),
            "timestamp": now.timestamp(),
            "day_of_week": now.strftime("%A")
        }


class CalculatorTool(SimpleTool):
    """Tool for performing mathematical calculations"""

    def __init__(self):
        super().__init__("calculate")

    async def execute(self, **kwargs) -> Dict[str, Any]:
        try:
            expression = kwargs.get("expression", "")
            # Security: Allow only numbers and mathematical operators
            safe_chars = set('0123456789+-*/().% ')
            if not all(c in safe_chars for c in expression):
                return {"error": "Invalid characters in expression"}

            result = eval(expression)
            return {
                "expression": expression,
                "result": result
            }
        except Exception as e:
            return {"error": str(e)}


class HttpGetTool(SimpleTool):
    """Tool for making HTTP GET requests"""

    def __init__(self):
        super().__init__("http_get")
        self.client = httpx.AsyncClient(timeout=30.0)

    async def execute(self, **kwargs) -> Dict[str, Any]:
        try:
            url = kwargs.get("url", "")
            response = await self.client.get(url)
            response.raise_for_status()

            try:
                data = response.json()
            except:
                data = response.text[:1000]  # Limit text length

            return {
                "url": url,
                "status_code": response.status_code,
                "data": data
            }
        except Exception as e:
            return {"error": str(e)}


class SearchTextTool(SimpleTool):
    """Tool for searching text content"""

    def __init__(self):
        super().__init__("search_text")

    async def execute(self, **kwargs) -> Dict[str, Any]:
        try:
            text = kwargs.get("text", "")
            query = kwargs.get("query", "")

            # Case-insensitive search
            matches = []
            lines = text.split('\n')

            for i, line in enumerate(lines):
                if query.lower() in line.lower():
                    matches.append({
                        "line_number": i + 1,
                        "content": line.strip()
                    })

            return {
                "query": query,
                "total_matches": len(matches),
                "matches": matches[:10]  # Limit results
            }
        except Exception as e:
            return {"error": str(e)}


class WeatherTool(SimpleTool):
    """Tool for getting weather information"""

    def __init__(self):
        super().__init__("get_weather")

    async def execute(self, **kwargs) -> Dict[str, Any]:
        city = kwargs.get("city", "Bangkok")
        # Mock weather data
        weather_data = {
            "Bangkok": {"temp": "32°C", "condition": "Sunny", "humidity": "65%"},
            "London": {"temp": "15°C", "condition": "Cloudy", "humidity": "80%"},
            "Tokyo": {"temp": "22°C", "condition": "Rainy", "humidity": "75%"}
        }

        return weather_data.get(city, {
            "city": city,
            "temp": "N/A",
            "condition": "Data not available",
            "humidity": "N/A"
        })


class ToolManager:
    """Manager for handling all tools"""

    def __init__(self):
        self.tools = {
            "get_time": TimeTool(),
            "calculate": CalculatorTool(),
            "http_get": HttpGetTool(),
            "search_text": SearchTextTool(),
            "get_weather": WeatherTool()
        }

    def get_tool(self, name: str) -> Optional[SimpleTool]:
        """Get a tool by name"""
        return self.tools.get(name)

    def extract_tool_calls(self, text: str) -> List[Dict[str, Any]]:
        """Extract tool calls from AI response text"""
        pattern = r'TOOL_USE:\s*(\w+)\((.*?)\)'
        matches = re.findall(pattern, text, re.DOTALL)

        tool_calls = []
        for tool_name, params_str in matches:
            try:
                params = {}
                if params_str.strip():
                    # Simple parameter parsing
                    param_matches = re.findall(r'(\w+)="([^"]*)"', params_str)
                    for key, value in param_matches:
                        params[key] = value

                tool_calls.append({
                    "tool": tool_name,
                    "parameters": params
                })
            except Exception as e:
                logger.warning(f"Failed to parse tool call: {e}")

        return tool_calls

    async def execute_tools(self, tool_calls: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Execute tools and return results"""
        results = {}

        for call in tool_calls:
            tool_name = call["tool"]
            parameters = call["parameters"]

            tool = self.get_tool(tool_name)
            if tool:
                try:
                    result = await tool.execute(**parameters)
                    results[tool_name] = result
                except Exception as e:
                    results[tool_name] = {"error": str(e)}
            else:
                results[tool_name] = {"error": f"Tool '{tool_name}' not found"}

        return results