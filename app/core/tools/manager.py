"""
Tool manager for handling all tools and their execution
"""
import re
import logging
from typing import Dict, Any, Optional, List
from .time_tool import TimeTool
from .calculator_tool import CalculatorTool
from .http_tool import HttpGetTool
from .search_tool import SearchTextTool
from .weather_tool import WeatherTool

logger = logging.getLogger(__name__)


class ToolManager:
    """Manager for handling all tools"""

    def __init__(self, weather_api_key: str = None):
        """Initialize tool manager with optional weather API key"""
        self.tools = {
            "get_time": TimeTool(),
            "calculate": CalculatorTool(),
            "http_get": HttpGetTool(),
            "search_text": SearchTextTool(),
            "get_weather": WeatherTool(api_key=weather_api_key)
        }

    def get_tool(self, name: str) -> Optional[object]:
        """Get a tool by name"""
        return self.tools.get(name)

    def list_tools(self) -> List[Dict[str, Any]]:
        """Get list of all available tools with their schemas"""
        return [tool.get_schema() for tool in self.tools.values()]

    def extract_tool_calls(self, text: str) -> List[Dict[str, Any]]:
        """Extract tool calls from AI response text"""
        # Pattern to match TOOL_USE: tool_name(param1="value1", param2="value2")
        pattern = r'TOOL_USE:\s*(\w+)\((.*?)\)'
        matches = re.findall(pattern, text, re.DOTALL)

        tool_calls = []
        for tool_name, params_str in matches:
            try:
                params = {}
                if params_str.strip():
                    # Enhanced parameter parsing
                    # Handle both quoted and unquoted parameters
                    param_patterns = [
                        r'(\w+)="([^"]*)"',  # param="value"
                        r'(\w+)=\'([^\']*)\'',  # param='value'
                        r'(\w+)=(\d+\.?\d*)',  # param=123 or param=123.45
                        r'(\w+)=(true|false)',  # param=true/false
                    ]

                    for pattern in param_patterns:
                        param_matches = re.findall(pattern, params_str)
                        for key, value in param_matches:
                            # Type conversion
                            if value.lower() in ('true', 'false'):
                                params[key] = value.lower() == 'true'
                            elif value.replace('.', '').isdigit():
                                params[key] = float(value) if '.' in value else int(value)
                            else:
                                params[key] = value

                tool_calls.append({
                    "tool": tool_name,
                    "parameters": params
                })

            except Exception as e:
                logger.warning(f"Failed to parse tool call '{tool_name}': {e}")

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
                    logger.info(f"Executed tool '{tool_name}' successfully")

                except Exception as e:
                    error_msg = f"Tool execution error: {str(e)}"
                    results[tool_name] = {
                        "success": False,
                        "error": error_msg
                    }
                    logger.error(f"Tool '{tool_name}' failed: {error_msg}")
            else:
                error_msg = f"Tool '{tool_name}' not found"
                results[tool_name] = {
                    "success": False,
                    "error": error_msg
                }
                logger.warning(error_msg)

        return results

    def get_system_template(self) -> str:
        """Generate system template with current tools"""
        tool_descriptions = []
        for tool in self.tools.values():
            tool_descriptions.append(f"- {tool.name}(): {tool.description}")

        template = f"""You are a helpful AI assistant with access to the following tools. When you need to use a tool, format it as:

TOOL_USE: tool_name(parameter1="value1", parameter2="value2")

Available tools:
{chr(10).join(tool_descriptions)}

Use these tools when appropriate to help answer user questions. Provide natural responses and explain what the tools returned."""

        return template

    async def close_all(self):
        """Close all tools that need cleanup"""
        for tool in self.tools.values():
            if hasattr(tool, 'close'):
                try:
                    await tool.close()
                except Exception as e:
                    logger.warning(f"Error closing tool {tool.name}: {e}")