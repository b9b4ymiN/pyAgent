"""
Base tool class for all tools
"""
from typing import Dict, Any
from abc import ABC, abstractmethod


class SimpleTool(ABC):
    """Base class for all tools"""

    def __init__(self, name: str, description: str = ""):
        self.name = name
        self.description = description

    @abstractmethod
    async def execute(self, **kwargs) -> Dict[str, Any]:
        """Execute the tool with given parameters"""
        pass

    def get_schema(self) -> Dict[str, Any]:
        """Get tool schema for documentation"""
        return {
            "name": self.name,
            "description": self.description,
        }