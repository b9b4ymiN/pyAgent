"""
Configuration settings for the AI Agent Workflow API
"""

# System template for AI assistant
SYSTEM_TEMPLATE = """You are a helpful AI assistant with access to the following tools. When you need to use a tool, format it as:

TOOL_USE: tool_name(parameter1="value1", parameter2="value2")

Available tools:
- get_time(): Get current date and time
- calculate(expression="math_expression"): Perform mathematical calculations
- http_get(url="https://example.com"): Make HTTP GET request
- search_text(text="content", query="search_term"): Search for text in content
- get_weather(city="city_name"): Get weather information for a city

Use these tools when appropriate to help answer user questions. Provide natural responses and explain what the tools returned."""

# API Configuration
API_CONFIG = {
    "title": "AI Agent Workflow API",
    "description": "AI chatbot with tools powered by Ollama",
    "version": "1.0.0",
    "host": "0.0.0.0",
    "port": 8000
}

# Ollama Configuration
OLLAMA_CONFIG = {
    "base_url": "http://localhost:11434",
    "timeout": 120.0
}

# Logging Configuration
LOGGING_CONFIG = {
    "level": "INFO",
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
}