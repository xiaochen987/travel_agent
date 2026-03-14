from __future__ import annotations

from travel_agent.tools.base import BaseTool


class WeatherTool(BaseTool):
    name = "weather"
    description = "Return weather condition and operational impact factor."

    def invoke(self, args: dict) -> dict:
        hour = int(args["hour"])
        city = args["city"]

        # 北京早高峰雪天场景
        if city.lower() == "beijing" and 7 <= hour <= 9:
            return {
                "city": city,
                "condition": "heavy_snow",
                "temperature": -3,
                "impact_factor": 1.38,
                "visibility": "low",
                "road_condition": "slippery"
            }

        # 上海晚高峰雨天场景
        if city.lower() == "shanghai" and hour >= 17:
            return {
                "city": city,
                "condition": "moderate_rain",
                "temperature": 12,
                "impact_factor": 1.22,
                "visibility": "moderate",
                "road_condition": "wet"
            }

        # 默认天气
        return {
            "city": city,
            "condition": "cloudy",
            "temperature": 16,
            "impact_factor": 1.03,
            "visibility": "good",
            "road_condition": "normal"
        }
