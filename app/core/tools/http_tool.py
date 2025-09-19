"""
HTTP tool for making web requests
"""
import httpx
from typing import Dict, Any
from .base import SimpleTool


class HttpGetTool(SimpleTool):
    """Tool for making HTTP GET requests"""

    def __init__(self):
        super().__init__(
            name="http_get",
            description="Make HTTP GET requests to fetch data from web APIs or websites"
        )
        self.client = httpx.AsyncClient(
            timeout=30.0,
            follow_redirects=True,
            headers={
                "User-Agent": "ChaiBot-Agent/1.0"
            }
        )

    async def execute(self, **kwargs) -> Dict[str, Any]:
        """Execute HTTP GET request"""
        try:
            url = kwargs.get("url", "").strip()
            headers = kwargs.get("headers", {})

            if not url:
                return {
                    "success": False,
                    "error": "No URL provided"
                }

            # Validate URL
            if not (url.startswith("http://") or url.startswith("https://")):
                return {
                    "success": False,
                    "error": "URL must start with http:// or https://"
                }

            # Merge custom headers
            request_headers = {**self.client.headers, **headers}

            response = await self.client.get(url, headers=request_headers)

            # Try to parse as JSON, fallback to text
            try:
                data = response.json()
                content_type = "json"
            except:
                data = response.text[:2000]  # Limit text length
                content_type = "text"

            return {
                "success": True,
                "url": url,
                "status_code": response.status_code,
                "content_type": content_type,
                "headers": dict(response.headers),
                "data": data,
                "response_size": len(response.content)
            }

        except httpx.TimeoutException:
            return {
                "success": False,
                "error": "Request timed out"
            }
        except httpx.RequestError as e:
            return {
                "success": False,
                "error": f"Request error: {str(e)}"
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"Unexpected error: {str(e)}"
            }

    async def close(self):
        """Close the HTTP client"""
        await self.client.aclose()