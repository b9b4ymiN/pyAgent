"""
Client implementations for external services
"""
import logging
from typing import Dict, Any
import httpx

logger = logging.getLogger(__name__)


class OllamaClient:
    """Client for interacting with Ollama API"""

    def __init__(self, base_url: str = "http://localhost:11434"):
        self.base_url = base_url.rstrip('/')
        self.client = httpx.AsyncClient(timeout=120.0)

    async def chat(self, model: str, message: str, system: str, temperature: float = 0.7) -> Dict[str, Any]:
        """Send chat request to Ollama API"""
        try:
            payload = {
                "model": model,
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": message}
                ],
                "stream": False,
                "options": {
                    "temperature": temperature
                }
            }

            response = await self.client.post(
                f"{self.base_url}/api/chat",
                json=payload
            )
            response.raise_for_status()

            result = response.json()

            return {
                "success": True,
                "response": result["message"]["content"],
                "model": model
            }

        except Exception as e:
            logger.error(f"Ollama API error: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "response": f"Error: {str(e)}"
            }