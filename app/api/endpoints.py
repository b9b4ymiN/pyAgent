"""
API endpoints for the AI Agent Workflow API
"""
from datetime import datetime
from fastapi import APIRouter

from app.models.schemas import ChatRequest, ChatResponse
from app.core.chatbot import SimpleChatbot
from app.core.config import API_CONFIG, SYSTEM_TEMPLATE

# Create router
router = APIRouter()

# Initialize chatbot
chatbot = SimpleChatbot()


@router.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    """Chat with the AI assistant"""
    return await chatbot.chat(request)


@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": API_CONFIG["title"]
    }


@router.get("/tools")
async def list_tools():
    """List available tools"""
    return {
        "tools": list(chatbot.tool_manager.tools.keys()),
        "system_template": SYSTEM_TEMPLATE
    }