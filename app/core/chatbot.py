"""
Chatbot implementation with tool integration
"""
import json
import logging
from datetime import datetime

from app.services.ollama_client import OllamaClient
from app.core.tools import ToolManager
from app.models.schemas import ChatRequest, ChatResponse
from app.core.config import SYSTEM_TEMPLATE

logger = logging.getLogger(__name__)


class SimpleChatbot:
    """Main chatbot class with tool integration"""

    def __init__(self, ollama_url: str = "http://localhost:11434"):
        self.ollama = OllamaClient(ollama_url)
        self.tool_manager = ToolManager()

    async def chat(self, request: ChatRequest) -> ChatResponse:
        """Process chat request and return response"""
        start_time = datetime.now()
        tools_used = []

        try:
            # Initial call to Ollama
            response = await self.ollama.chat(
                model=request.model,
                message=request.message,
                system=SYSTEM_TEMPLATE,
                temperature=request.temperature
            )

            if not response["success"]:
                return ChatResponse(
                    response=response["response"],
                    tools_used=[],
                    execution_time=(datetime.now() - start_time).total_seconds()
                )

            ai_response = response["response"]

            # Check for tool calls
            tool_calls = self.tool_manager.extract_tool_calls(ai_response)

            if tool_calls:
                # Execute tools
                tool_results = await self.tool_manager.execute_tools(tool_calls)
                tools_used = list(tool_results.keys())

                # Create tool summary
                tool_summary = "Tool Results:\n"
                for tool_name, result in tool_results.items():
                    tool_summary += f"- {tool_name}: {json.dumps(result, ensure_ascii=False, indent=2)}\n"

                # Second call to AI with tool results
                final_message = f"Original question: {request.message}\n\n{tool_summary}\n\nPlease provide a complete answer based on the tool results above."

                final_response = await self.ollama.chat(
                    model=request.model,
                    message=final_message,
                    system="You are a helpful assistant. Provide a natural, comprehensive answer based on the tool results provided.",
                    temperature=request.temperature
                )

                if final_response["success"]:
                    ai_response = final_response["response"]

            execution_time = (datetime.now() - start_time).total_seconds()

            return ChatResponse(
                response=ai_response,
                tools_used=tools_used,
                execution_time=execution_time
            )

        except Exception as e:
            logger.error(f"Chat error: {str(e)}")
            return ChatResponse(
                response=f"Error occurred: {str(e)}",
                tools_used=[],
                execution_time=(datetime.now() - start_time).total_seconds()
            )