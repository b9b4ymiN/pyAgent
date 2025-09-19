"""
Chatbot implementation with tool integration and multiple AI provider support
"""
import json
import logging
from datetime import datetime

from app.services.ollama_client import OllamaClient
from app.services.gemini_client import GeminiClient
from app.core.tools.manager import ToolManager
from app.models.schemas import ChatRequest, ChatResponse
from app.core.config import (
    AI_PROVIDERS,
    DEFAULT_AI_PROVIDER,
    EXTERNAL_API_KEYS,
    get_ai_provider_config,
    is_provider_available
)

logger = logging.getLogger(__name__)


class SimpleChatbot:
    """Main chatbot class with tool integration and multiple AI provider support"""

    def __init__(self):
        # Initialize AI clients
        self.clients = {}

        # Initialize Ollama client
        if is_provider_available("ollama"):
            ollama_config = get_ai_provider_config("ollama")
            self.clients["ollama"] = OllamaClient(ollama_config["base_url"])

        # Initialize Gemini client
        if is_provider_available("gemini"):
            gemini_config = get_ai_provider_config("gemini")
            self.clients["gemini"] = GeminiClient(
                api_key=gemini_config["api_key"],
                base_url=gemini_config["base_url"]
            )

        # Initialize tool manager with API keys
        self.tool_manager = ToolManager(
            weather_api_key=EXTERNAL_API_KEYS.get("openweather")
        )

    def _get_client(self, provider: str):
        """Get AI client for specified provider"""
        if provider not in self.clients:
            available_providers = list(self.clients.keys())
            raise ValueError(f"Provider '{provider}' not available. Available providers: {available_providers}")
        return self.clients[provider]

    def _validate_model_for_provider(self, provider: str, model: str) -> str:
        """Validate and potentially adjust model for provider"""
        provider_config = get_ai_provider_config(provider)
        supported_models = provider_config.get("supported_models", [])

        if model in supported_models:
            return model

        # Fallback to default model for provider
        default_model = provider_config.get("default_model")
        logger.warning(f"Model '{model}' not supported by {provider}. Using default: {default_model}")
        return default_model

    async def chat(self, request: ChatRequest) -> ChatResponse:
        """Process chat request and return response"""
        start_time = datetime.now()
        tools_used = []

        try:
            # Validate provider
            provider = request.provider or DEFAULT_AI_PROVIDER
            if not is_provider_available(provider):
                available_providers = [p for p in AI_PROVIDERS.keys() if is_provider_available(p)]
                if available_providers:
                    provider = available_providers[0]
                    logger.warning(f"Requested provider '{request.provider}' not available. Using: {provider}")
                else:
                    raise ValueError("No AI providers are available")

            # Validate model
            model = self._validate_model_for_provider(provider, request.model)

            # Get client
            client = self._get_client(provider)

            # Get system template with current tools
            system_template = self.tool_manager.get_system_template()

            # Initial call to AI
            response = await client.chat(
                model=model,
                message=request.message,
                system=system_template,
                temperature=request.temperature
            )

            if not response["success"]:
                return ChatResponse(
                    response=response["response"],
                    tools_used=[],
                    execution_time=(datetime.now() - start_time).total_seconds(),
                    provider=provider,
                    model=model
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

                final_response = await client.chat(
                    model=model,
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
                execution_time=execution_time,
                provider=provider,
                model=model
            )

        except Exception as e:
            logger.error(f"Chat error: {str(e)}")
            return ChatResponse(
                response=f"Error occurred: {str(e)}",
                tools_used=[],
                execution_time=(datetime.now() - start_time).total_seconds(),
                provider=request.provider or DEFAULT_AI_PROVIDER,
                model=request.model
            )

    async def close(self):
        """Close all clients and tools"""
        # Close AI clients
        for client in self.clients.values():
            if hasattr(client, 'close'):
                try:
                    await client.close()
                except Exception as e:
                    logger.warning(f"Error closing AI client: {e}")

        # Close tools
        await self.tool_manager.close_all()