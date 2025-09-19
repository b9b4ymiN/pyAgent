# AI Agent Workflow API

A powerful and modular AI chatbot API that integrates with Ollama and provides various tools for enhanced functionality.

## Features

- 🤖 **AI Chat**: Powered by Ollama with support for multiple models
- 🛠️ **Tool Integration**: Built-in tools for time, calculations, HTTP requests, text search, and weather
- 📦 **Modular Architecture**: Clean separation of concerns with dedicated modules
- 🚀 **FastAPI**: High-performance API with automatic documentation
- ⚡ **Async Support**: Non-blocking operations for better performance
- 🔍 **Health Monitoring**: Built-in health check and tool listing endpoints

## Project Structure

```
ChaiBot/
├── main.py                          # FastAPI application entry point
├── requirements.txt                 # Python dependencies
├── README.md                       # This file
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
│   │   ├── tools.py               # Tool implementations and manager
│   │   └── chatbot.py             # Main chatbot logic
│   ├── models/                    # Data models
│   │   ├── __init__.py
│   │   └── schemas.py             # Pydantic data models
│   └── services/                  # External services
│       ├── __init__.py
│       └── ollama_client.py       # Ollama API client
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

3. **Install and start Ollama**
   - Download from [https://ollama.ai](https://ollama.ai)
   - Start Ollama service
   - Pull a model: `ollama pull llama3.2`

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
Send a message to the AI assistant.

**Request Body:**
```json
{
    "message": "What time is it?",
    "model": "llama3.2",
    "temperature": 0.7
}
```

**Response:**
```json
{
    "response": "The current time is 2024-01-15 14:30:45",
    "tools_used": ["get_time"],
    "execution_time": 1.234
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

#### GET /tools
List available tools.

**Response:**
```json
{
    "tools": ["get_time", "calculate", "http_get", "search_text", "get_weather"],
    "system_template": "..."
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