"""
Gemini API client implementation
"""
import logging
from typing import Dict, Any
import httpx

logger = logging.getLogger(__name__)


class GeminiClient:
    """Client for interacting with Google Gemini API"""

    def __init__(self, api_key: str, base_url: str = "https://generativelanguage.googleapis.com/v1beta"):
        self.api_key = api_key
        self.base_url = base_url.rstrip('/')
        self.client = httpx.AsyncClient(timeout=120.0)

    async def chat(self, model: str, message: str, system: str, temperature: float = 0.7) -> Dict[str, Any]:
        """Send chat request to Gemini API"""
        try:
            # Gemini API endpoint
            url = f"{self.base_url}/models/{model}:generateContent"

            # Prepare the request payload
            payload = {
                "contents": [
                    {
                        "parts": [
                            {"text": f"{system}\n\nUser: {message}"}
                        ]
                    }
                ],
                "generationConfig": {
                    "temperature": temperature,
                    "maxOutputTokens": 2048,
                    "topP": 0.8,
                    "topK": 10
                }
            }

            headers = {
                "Content-Type": "application/json"
            }

            # Add API key as query parameter
            params = {"key": self.api_key}

            response = await self.client.post(
                url,
                json=payload,
                headers=headers,
                params=params
            )
            response.raise_for_status()

            result = response.json()

            # Extract the response text from Gemini's response format
            if "candidates" in result and len(result["candidates"]) > 0:
                content = result["candidates"][0]["content"]["parts"][0]["text"]
                return {
                    "success": True,
                    "response": content,
                    "model": model
                }
            else:
                return {
                    "success": False,
                    "error": "No response from Gemini",
                    "response": "No response generated"
                }

        except Exception as e:
            logger.error(f"Gemini API error: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "response": f"Error: {str(e)}"
            }

    async def close(self):
        """Close the HTTP client"""
        await self.client.aclose()