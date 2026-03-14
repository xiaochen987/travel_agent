from __future__ import annotations

from datetime import datetime, timedelta

from travel_agent.tools.base import BaseTool


class WeatherQueryTool(BaseTool):
    """天气查询工具 - 模拟真实天气数据"""
    name = "weather_query"
    description = "查询目的地天气，包括温度、降雨、穿衣建议等"

    def invoke(self, args: dict) -> dict:
        destination = args.get("destination", "").lower()
        date = args.get("date", datetime.now().strftime("%Y-%m-%d"))
        days = args.get("days", 7)

        # 解析日期
        try:
            query_date = datetime.strptime(date, "%Y-%m-%d")
        except:
            query_date = datetime.now()

        # 生成多日天气预报
        forecast = []
        for i in range(days):
            current_date = query_date + timedelta(days=i)
            forecast.append(self._get_daily_weather(destination, current_date))

        return {
            "destination": destination,
            "query_date": date,
            "forecast_days": days,
            "forecast": forecast,
            "overall_recommendation": self._get_overall_recommendation(destination, query_date),
            "packing_advice": self._get_packing_advice(destination, query_date)
        }

    def _get_daily_weather(self, destination: str, date: datetime) -> dict:
        """获取单日天气"""
        month = date.month

        # 京都天气
        if "京都" in destination or "kyoto" in destination:
            if month in [3, 4]:  # 春季
                return {
                    "date": date.strftime("%Y-%m-%d"),
                    "temperature": {"high": 18, "low": 8, "avg": 13},
                    "condition": "多云",
                    "rain_probability": 30,
                    "humidity": 60,
                    "clothing": "薄外套+长袖"
                }
            elif month in [11, 12]:  # 秋冬季
                return {
                    "date": date.strftime("%Y-%m-%d"),
                    "temperature": {"high": 15, "low": 5, "avg": 10},
                    "condition": "晴",
                    "rain_probability": 20,
                    "humidity": 55,
                    "clothing": "外套+毛衣"
                }
            else:  # 夏季
                return {
                    "date": date.strftime("%Y-%m-%d"),
                    "temperature": {"high": 32, "low": 24, "avg": 28},
                    "condition": "晴转多云",
                    "rain_probability": 40,
                    "humidity": 75,
                    "clothing": "短袖+防晒"
                }

        # 马尔代夫天气
        elif "马尔代夫" in destination or "maldives" in destination:
            if month in [11, 12, 1, 2, 3, 4]:  # 旱季
                return {
                    "date": date.strftime("%Y-%m-%d"),
                    "temperature": {"high": 30, "low": 25, "avg": 28},
                    "condition": "晴",
                    "rain_probability": 10,
                    "humidity": 70,
                    "clothing": "夏装+防晒"
                }
            else:  # 雨季
                return {
                    "date": date.strftime("%Y-%m-%d"),
                    "temperature": {"high": 29, "low": 25, "avg": 27},
                    "condition": "阵雨",
                    "rain_probability": 60,
                    "humidity": 80,
                    "clothing": "夏装+雨具"
                }

        # 成都天气
        elif "成都" in destination or "chengdu" in destination:
            if month in [3, 4, 5, 10, 11]:  # 春秋
                return {
                    "date": date.strftime("%Y-%m-%d"),
                    "temperature": {"high": 22, "low": 14, "avg": 18},
                    "condition": "多云",
                    "rain_probability": 40,
                    "humidity": 75,
                    "clothing": "薄外套+长袖"
                }
            elif month in [6, 7, 8]:  # 夏季
                return {
                    "date": date.strftime("%Y-%m-%d"),
                    "temperature": {"high": 32, "low": 24, "avg": 28},
                    "condition": "阴",
                    "rain_probability": 70,
                    "humidity": 85,
                    "clothing": "短袖+雨具"
                }
            else:  # 冬季
                return {
                    "date": date.strftime("%Y-%m-%d"),
                    "temperature": {"high": 12, "low": 5, "avg": 8},
                    "condition": "阴",
                    "rain_probability": 30,
                    "humidity": 70,
                    "clothing": "厚外套+毛衣"
                }

        # 默认天气
        else:
            return {
                "date": date.strftime("%Y-%m-%d"),
                "temperature": {"high": 25, "low": 15, "avg": 20},
                "condition": "晴",
                "rain_probability": 20,
                "humidity": 60,
                "clothing": "舒适便装"
            }

    def _get_overall_recommendation(self, destination: str, date: datetime) -> str:
        """获取总体推荐"""
        month = date.month

        if "京都" in destination or "kyoto" in destination:
            if month in [3, 4]:
                return "3-4月是京都樱花季，最佳旅行时间，但人流量大，需提前预订"
            elif month in [11, 12]:
                return "11-12月是京都红叶季，景色优美，天气凉爽"
            else:
                return " Kyoto夏季较热潮湿，冬季较冷，建议春秋出行"

        elif "马尔代夫" in destination or "maldives" in destination:
            if month in [11, 12, 1, 2, 3, 4]:
                return "11月-次年4月是马尔代夫旱季，最佳旅行时间，阳光充足"
            else:
                return "5-10月是雨季，降雨较多，但价格便宜，人少"

        elif "成都" in destination or "chengdu" in destination:
            if month in [3, 4, 5, 10, 11]:
                return "春秋两季气候宜人，最佳旅行时间"
            else:
                return "夏季炎热多雨，冬季阴冷，注意防雨保暖"

        return "建议根据当地天气情况准备衣物和行程"

    def _get_packing_advice(self, destination: str, date: datetime) -> list:
        """获取打包建议"""
        month = date.month

        base_advice = [
            "护照、身份证、签证",
            "手机、充电宝（注意额定容量）",
            "转换插头（如需要）",
            "常用药品+处方药（带医生证明）",
            "旅游保险单"
        ]

        if "京都" in destination or "kyoto" in destination:
            if month in [3, 4]:
                return base_advice + [
                    "薄外套、长袖（早晚温差大）",
                    "舒适步行鞋（京都需大量步行）",
                    "防晒霜、墨镜、帽子",
                    "雨伞（春季多雨）"
                ]
            else:
                return base_advice + [
                    "根据季节准备合适衣物",
                    "舒适步行鞋",
                    "防晒用品"
                ]

        elif "马尔代夫" in destination or "maldives" in destination:
            return base_advice + [
                "泳装、沙滩装、遮阳帽",
                "高倍防晒霜（紫外线超强）",
                "墨镜、沙滩巾",
                "潜水装备（如自有）",
                "水下相机（可选）",
                "防蚊液"
            ]

        elif "成都" in destination or "chengdu" in destination:
            return base_advice + [
                "根据季节准备合适衣物",
                "舒适步行鞋",
                "雨伞（成都多雨）",
                "肠胃药（成都美食辛辣）"
            ]

        return base_advice
