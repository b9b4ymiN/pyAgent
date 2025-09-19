"""
API endpoints for the AI Agent Workflow API
"""
from datetime import datetime
from fastapi import APIRouter, HTTPException
from typing import List

from app.models.schemas import ChatRequest, ChatResponse, SystemInfo, ProviderInfo
from app.core.chatbot import SimpleChatbot
from app.core.config import (
    API_CONFIG,
    AI_PROVIDERS,
    DEFAULT_AI_PROVIDER,
    get_available_providers,
    is_provider_available,
    get_ai_provider_config
)

# Create router
router = APIRouter()

# Initialize chatbot
chatbot = SimpleChatbot()


@router.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    """Chat with the AI assistant using specified provider and model"""
    try:
        return await chatbot.chat(request)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
async def health_check():
    """Health check endpoint"""
    available_providers = get_available_providers()
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": API_CONFIG["title"],
        "version": API_CONFIG["version"],
        "providers_available": len(available_providers),
        "default_provider": DEFAULT_AI_PROVIDER
    }


@router.get("/system", response_model=SystemInfo)
async def system_info():
    """Get system information including available providers and tools"""
    available_providers = []

    for provider_name, provider_config in AI_PROVIDERS.items():
        provider_info = ProviderInfo(
            name=provider_config["name"],
            available=is_provider_available(provider_name),
            supported_models=provider_config["supported_models"],
            default_model=provider_config["default_model"]
        )
        available_providers.append(provider_info)

    # Get available tools
    tool_schemas = chatbot.tool_manager.list_tools()
    available_tools = [tool["name"] for tool in tool_schemas]

    return SystemInfo(
        version=API_CONFIG["version"],
        available_providers=available_providers,
        available_tools=available_tools,
        default_provider=DEFAULT_AI_PROVIDER
    )


@router.get("/providers")
async def list_providers():
    """List all AI providers with their availability status"""
    providers = {}
    for provider_name, provider_config in AI_PROVIDERS.items():
        providers[provider_name] = {
            "name": provider_config["name"],
            "available": is_provider_available(provider_name),
            "supported_models": provider_config["supported_models"],
            "default_model": provider_config["default_model"]
        }
    return {
        "providers": providers,
        "default_provider": DEFAULT_AI_PROVIDER,
        "available_count": len(get_available_providers())
    }


@router.get("/tools")
async def list_tools():
    """List available tools with their descriptions"""
    tool_schemas = chatbot.tool_manager.list_tools()
    system_template = chatbot.tool_manager.get_system_template()

    return {
        "tools": tool_schemas,
        "system_template": system_template,
        "tool_count": len(tool_schemas)
    }


@router.get("/providers/{provider_name}")
async def get_provider_info(provider_name: str):
    """Get detailed information about a specific provider"""
    if provider_name not in AI_PROVIDERS:
        raise HTTPException(status_code=404, detail=f"Provider '{provider_name}' not found")

    provider_config = get_ai_provider_config(provider_name)
    return {
        "name": provider_config["name"],
        "available": is_provider_available(provider_name),
        "supported_models": provider_config["supported_models"],
        "default_model": provider_config["default_model"],
        "configuration": {
            key: value for key, value in provider_config.items()
            if key not in ["api_key"]  # Don't expose sensitive information
        }
    }