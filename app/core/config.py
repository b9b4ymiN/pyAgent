"""
Configuration settings for the AI Agent Workflow API
"""
import os
from typing import Dict, Any

# API Configuration
API_CONFIG = {
    "title": "AI Agent Workflow API",
    "description": "AI chatbot with tools powered by Ollama and Gemini",
    "version": "2.0.0",
    "host": "0.0.0.0",
    "port": 8000
}

# AI Provider Configurations
AI_PROVIDERS = {
    "ollama": {
        "name": "Ollama",
        "base_url": os.getenv("OLLAMA_URL", "http://localhost:11434"),
        "timeout": 120.0,
        "default_model": "llama3.2",
        "supported_models": ["llama3.2", "llama2", "codellama", "mistral", "phi"]
    },
    "gemini": {
        "name": "Google Gemini",
        "base_url": "https://generativelanguage.googleapis.com/v1beta",
        "api_key": os.getenv("GEMINI_API_KEY"),
        "timeout": 120.0,
        "default_model": "gemini-pro",
        "supported_models": ["gemini-pro", "gemini-pro-vision"]
    }
}

# External API Keys
EXTERNAL_API_KEYS = {
    "openweather": os.getenv("OPENWEATHER_API_KEY"),
    "gemini": os.getenv("GEMINI_API_KEY")
}

# Default AI Provider
DEFAULT_AI_PROVIDER = os.getenv("DEFAULT_AI_PROVIDER", "ollama")

# Logging Configuration
LOGGING_CONFIG = {
    "level": os.getenv("LOG_LEVEL", "INFO"),
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
}

# Tool Configuration
TOOL_CONFIG = {
    "max_execution_time": 30.0,  # seconds
    "max_search_results": 20,
    "http_timeout": 30.0,
    "weather_cache_ttl": 300,  # 5 minutes
}

# Security Configuration
SECURITY_CONFIG = {
    "allowed_domains": [],  # Empty means all domains allowed
    "blocked_domains": ["localhost", "127.0.0.1"],  # Block local requests by default
    "max_request_size": 1024 * 1024,  # 1MB
    "rate_limit": {
        "requests_per_minute": 60,
        "burst_size": 10
    }
}

def get_ai_provider_config(provider: str) -> Dict[str, Any]:
    """Get configuration for specific AI provider"""
    return AI_PROVIDERS.get(provider, AI_PROVIDERS[DEFAULT_AI_PROVIDER])

def is_provider_available(provider: str) -> bool:
    """Check if AI provider is available and configured"""
    config = AI_PROVIDERS.get(provider)
    if not config:
        return False

    # Check if required API key is available for providers that need it
    if provider == "gemini":
        return config["api_key"] is not None

    return True

def get_available_providers() -> list:
    """Get list of available and configured AI providers"""
    return [name for name in AI_PROVIDERS.keys() if is_provider_available(name)]