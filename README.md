# AI Agent Workflow API v2.0

A powerful and modular AI chatbot API that supports multiple AI providers (Ollama & Gemini) with extensive tool integration.

## 🆕 What's New in v2.0

- **Multi-Provider Support**: Choose between Ollama and Google Gemini
- **Modular Tools**: Each tool is now in a separate file for better maintainability
- **Enhanced Security**: Better input validation and security configurations
- **Improved API**: New endpoints for provider and system information
- **Environment Configuration**: Easy setup with environment variables
- **Better Error Handling**: More robust error handling and logging

## Features

- 🤖 **Multi-AI Support**: Powered by Ollama and Google Gemini with automatic fallback
- 🛠️ **Modular Tools**: Enhanced tools for time, calculations, HTTP requests, text search, and weather
- 📦 **Clean Architecture**: Organized folder structure with separated concerns
- 🚀 **FastAPI**: High-performance API with automatic documentation
- ⚡ **Async Support**: Non-blocking operations for better performance
- 🔍 **System Monitoring**: Comprehensive health check and system information endpoints
- 🔒 **Security**: Built-in security configurations and rate limiting
- 🌍 **Environment Ready**: Easy configuration through environment variables

## Project Structure

```
ChaiBot/
├── main.py                          # FastAPI application entry point
├── requirements.txt                 # Python dependencies
├── README.md                       # This file
├── .env.example                    # Environment configuration template
├── docs/                           # Documentation files
├── tests/                          # Test files
├── app/                            # Main application package
│   ├── __init__.py
│   ├── api/                        # API layer
│   │   ├── __init__.py
│   │   └── endpoints.py           # API routes and endpoints
│   ├── core/                      # Core business logic
│   │   ├── __init__.py
│   │   ├── config.py              # Configuration settings
│   │   ├── chatbot.py             # Main chatbot logic
│   │   └── tools/                 # Individual tool implementations
│   │       ├── __init__.py
│   │       ├── base.py            # Base tool class
│   │       ├── manager.py         # Tool manager
│   │       ├── time_tool.py       # Time and date tool
│   │       ├── calculator_tool.py # Mathematical calculations
│   │       ├── http_tool.py       # HTTP requests
│   │       ├── search_tool.py     # Text search functionality
│   │       └── weather_tool.py    # Weather information
│   ├── models/                    # Data models
│   │   ├── __init__.py
│   │   └── schemas.py             # Pydantic data models
│   └── services/                  # External services
│       ├── __init__.py
│       ├── ollama_client.py       # Ollama API client
│       └── gemini_client.py       # Google Gemini API client
└── ai_agent_workflow_api.py        # Original file (legacy)
```

## Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd ChaiBot
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Environment Configuration**
   ```bash
   cp .env.example .env
   # Edit .env file with your API keys and preferences
   ```

4. **Set up AI Providers**

   **For Ollama (Local AI):**
   - Download from [https://ollama.ai](https://ollama.ai)
   - Start Ollama service
   - Pull a model: `ollama pull llama3.2`

   **For Google Gemini (Cloud AI):**
   - Get API key from [Google AI Studio](https://makersuite.google.com/app/apikey)
   - Add to `.env`: `GEMINI_API_KEY=your_api_key_here`

5. **Optional: Weather API**
   - Get free API key from [OpenWeatherMap](https://openweathermap.org/api)
   - Add to `.env`: `OPENWEATHER_API_KEY=your_api_key_here`

## Usage

### Starting the API Server

```bash
python main.py
```

The server will start on `http://localhost:8000`

### API Documentation

Visit `http://localhost:8000/docs` for interactive API documentation.

### API Endpoints

#### POST /chat
Send a message to the AI assistant with provider and model selection.

**Request Body:**
```json
{
    "message": "What time is it?",
    "model": "llama3.2",
    "provider": "ollama",
    "temperature": 0.7,
    "max_tokens": 2048
}
```

**Response:**
```json
{
    "response": "The current time is 2024-01-15 14:30:45",
    "tools_used": ["get_time"],
    "execution_time": 1.234,
    "provider": "ollama",
    "model": "llama3.2"
}
```

#### GET /health
Check API health status.

**Response:**
```json
{
    "status": "healthy",
    "timestamp": "2024-01-15T14:30:45.123456",
    "service": "AI Agent Workflow API"
}
```

#### GET /system
Get comprehensive system information.

**Response:**
```json
{
    "version": "2.0.0",
    "available_providers": [
        {
            "name": "Ollama",
            "available": true,
            "supported_models": ["llama3.2", "llama2", "codellama"],
            "default_model": "llama3.2"
        }
    ],
    "available_tools": ["get_time", "calculate", "http_get", "search_text", "get_weather"],
    "default_provider": "ollama"
}
```

#### GET /providers
List all AI providers with availability.

**Response:**
```json
{
    "providers": {
        "ollama": {
            "name": "Ollama",
            "available": true,
            "supported_models": ["llama3.2", "llama2"],
            "default_model": "llama3.2"
        },
        "gemini": {
            "name": "Google Gemini",
            "available": false,
            "supported_models": ["gemini-pro"],
            "default_model": "gemini-pro"
        }
    },
    "default_provider": "ollama",
    "available_count": 1
}
```

#### GET /tools
List available tools with descriptions.

**Response:**
```json
{
    "tools": [
        {
            "name": "get_time",
            "description": "Get current date and time information"
        }
    ],
    "system_template": "...",
    "tool_count": 5
}
```

#### GET /providers/{provider_name}
Get detailed information about a specific provider.

**Response:**
```json
{
    "name": "Ollama",
    "available": true,
    "supported_models": ["llama3.2", "llama2"],
    "default_model": "llama3.2",
    "configuration": {
        "base_url": "http://localhost:11434",
        "timeout": 120.0
    }
}
```

## Available Tools

### 1. Time Tool (`get_time`)
Get current date and time information.

**Usage in chat:**
```
TOOL_USE: get_time()
```

**Returns:**
- Current time and date
- Timestamp
- Day of the week

### 2. Calculator Tool (`calculate`)
Perform mathematical calculations.

**Usage in chat:**
```
TOOL_USE: calculate(expression="2 + 2 * 3")
```

**Returns:**
- Expression and result
- Error handling for invalid expressions

### 3. HTTP GET Tool (`http_get`)
Make HTTP GET requests to external APIs.

**Usage in chat:**
```
TOOL_USE: http_get(url="https://api.example.com/data")
```

**Returns:**
- Status code
- Response data (JSON or text)

### 4. Text Search Tool (`search_text`)
Search for text within content.

**Usage in chat:**
```
TOOL_USE: search_text(text="content to search", query="search term")
```

**Returns:**
- Total matches found
- Line numbers and content of matches

### 5. Weather Tool (`get_weather`)
Get weather information for cities.

**Usage in chat:**
```
TOOL_USE: get_weather(city="Bangkok")
```

**Returns:**
- Temperature
- Weather condition
- Humidity

## Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `OLLAMA_URL` | `http://localhost:11434` | Ollama API URL |
| `API_HOST` | `0.0.0.0` | API server host |
| `API_PORT` | `8000` | API server port |

### Adding New Tools

1. **Create a new tool class** in `app/core/tools.py`:
   ```python
   class MyCustomTool(SimpleTool):
       def __init__(self):
           super().__init__("my_tool")

       async def execute(self, **kwargs) -> Dict[str, Any]:
           # Tool implementation
           return {"result": "success"}
   ```

2. **Register the tool** in `ToolManager.__init__()` in the same file:
   ```python
   self.tools = {
       # ... existing tools
       "my_tool": MyCustomTool()
   }
   ```

3. **Update the system template** in `app/core/config.py` to include the new tool description.

## Development

### Running in Development Mode

```bash
python main.py
```

The server will automatically reload when files change.

### Testing

You can test the API using curl:

```bash
# Health check
curl http://localhost:8000/health

# Chat request
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What time is it?"}'

# List tools
curl http://localhost:8000/tools
```

## Architecture

### Modular Design

The application follows a clean modular architecture with proper separation of concerns:

- **`app/api/`**: API layer with FastAPI routes and endpoints
- **`app/core/`**: Core business logic including chatbot, tools, and configuration
- **`app/models/`**: Data models and Pydantic schemas
- **`app/services/`**: External service integrations (Ollama client)
- **`main.py`**: Application entry point and FastAPI setup
- **`tests/`**: Unit and integration tests
- **`docs/`**: Additional documentation

### Flow Diagram

```
User Request → FastAPI → Chatbot → Ollama → Tool Detection → Tool Execution → Response
```

1. User sends chat request
2. FastAPI routes to chatbot
3. Chatbot sends message to Ollama
4. AI response is analyzed for tool usage
5. Tools are executed if detected
6. Final response is generated with tool results
7. Response is returned to user

## Security Considerations

- Calculator tool uses expression validation
- HTTP requests have timeout limits
- Text responses are truncated to prevent abuse
- Input sanitization for all tools

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For issues and questions:
- Create an issue on GitHub
- Check the API documentation at `/docs`
- Review the logs for debugging information

## Changelog

### v1.0.0
- Initial release
- Modular architecture implementation
- Five core tools included
- FastAPI integration
- Ollama client integration