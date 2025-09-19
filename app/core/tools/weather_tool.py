"""
Weather tool for getting weather information
"""
import httpx
from typing import Dict, Any
from .base import SimpleTool


class WeatherTool(SimpleTool):
    """Tool for getting weather information"""

    def __init__(self, api_key: str = None):
        super().__init__(
            name="get_weather",
            description="Get weather information for cities worldwide"
        )
        self.api_key = api_key
        self.client = httpx.AsyncClient(timeout=30.0)

        # Mock weather data for when API key is not available
        self.mock_weather_data = {
            "Bangkok": {
                "temp": "32°C",
                "condition": "Sunny",
                "humidity": "65%",
                "wind": "10 km/h",
                "pressure": "1013 hPa"
            },
            "London": {
                "temp": "15°C",
                "condition": "Cloudy",
                "humidity": "80%",
                "wind": "15 km/h",
                "pressure": "1020 hPa"
            },
            "Tokyo": {
                "temp": "22°C",
                "condition": "Rainy",
                "humidity": "75%",
                "wind": "8 km/h",
                "pressure": "1018 hPa"
            },
            "New York": {
                "temp": "18°C",
                "condition": "Partly Cloudy",
                "humidity": "60%",
                "wind": "12 km/h",
                "pressure": "1015 hPa"
            },
            "Paris": {
                "temp": "16°C",
                "condition": "Overcast",
                "humidity": "70%",
                "wind": "14 km/h",
                "pressure": "1012 hPa"
            }
        }

    async def _get_real_weather(self, city: str) -> Dict[str, Any]:
        """Get real weather data from OpenWeatherMap API"""
        try:
            url = "http://api.openweathermap.org/data/2.5/weather"
            params = {
                "q": city,
                "appid": self.api_key,
                "units": "metric"
            }

            response = await self.client.get(url, params=params)
            response.raise_for_status()

            data = response.json()

            return {
                "success": True,
                "city": data["name"],
                "country": data["sys"]["country"],
                "temp": f"{data['main']['temp']:.1f}°C",
                "feels_like": f"{data['main']['feels_like']:.1f}°C",
                "condition": data["weather"][0]["description"].title(),
                "humidity": f"{data['main']['humidity']}%",
                "pressure": f"{data['main']['pressure']} hPa",
                "wind": f"{data['wind'].get('speed', 0)} m/s",
                "visibility": f"{data.get('visibility', 0) / 1000:.1f} km",
                "source": "OpenWeatherMap"
            }

        except httpx.HTTPStatusError as e:
            if e.response.status_code == 404:
                return {
                    "success": False,
                    "error": f"City '{city}' not found"
                }
            else:
                return {
                    "success": False,
                    "error": f"Weather API error: {e.response.status_code}"
                }
        except Exception as e:
            return {
                "success": False,
                "error": f"Failed to fetch weather data: {str(e)}"
            }

    async def execute(self, **kwargs) -> Dict[str, Any]:
        """Execute weather lookup"""
        try:
            city = kwargs.get("city", "Bangkok").strip().title()

            if not city:
                return {
                    "success": False,
                    "error": "No city provided"
                }

            # If API key is available, use real weather data
            if self.api_key:
                return await self._get_real_weather(city)

            # Otherwise, use mock data
            weather_info = self.mock_weather_data.get(city)

            if weather_info:
                return {
                    "success": True,
                    "city": city,
                    "source": "Mock Data",
                    **weather_info
                }
            else:
                return {
                    "success": True,
                    "city": city,
                    "source": "Mock Data",
                    "temp": "N/A",
                    "condition": "Data not available",
                    "humidity": "N/A",
                    "wind": "N/A",
                    "pressure": "N/A",
                    "note": f"Mock weather data for '{city}' not available. Available cities: {', '.join(self.mock_weather_data.keys())}"
                }

        except Exception as e:
            return {
                "success": False,
                "error": f"Weather tool error: {str(e)}"
            }

    async def close(self):
        """Close the HTTP client"""
        await self.client.aclose()