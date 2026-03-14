"""
天气数据爬虫
使用免费天气API获取目的地天气信息
"""

from typing import Dict, List, Any
from .base_scraper import BaseScraper
import logging

logger = logging.getLogger(__name__)


class WeatherScraper(BaseScraper):
    """天气数据爬虫"""

    def __init__(self, api_key: str = None):
        super().__init__(delay_range=(0.5, 1))

        # 使用Open-Meteo免费API（无需API密钥）
        self.weather_api = 'https://api.open-meteo.com/v1/forecast'

        # 城市坐标映射 (纬度, 经度) - 扩展版本
        self.city_coordinates = {
            # 日本
            '东京': (35.6762, 139.6503),
            '大阪': (34.6937, 135.5023),
            '京都': (35.0116, 135.7681),
            '北海道': (43.0642, 141.3469),
            '福冈': (33.5904, 130.4017),
            '冲绳': (26.2124, 127.6792),
            '名古屋': (35.1815, 136.9066),
            # 韩国
            '首尔': (37.5665, 126.9780),
            '釜山': (35.1796, 129.0756),
            '济州': (33.4996, 126.5312),
            # 泰国
            '曼谷': (13.7563, 100.5018),
            '清迈': (18.7883, 98.9853),
            '普吉': (7.8804, 98.3923),
            '芭提雅': (12.9236, 100.8825),
            # 新加坡
            '新加坡': (1.3521, 103.8198),
            # 马来西亚
            '吉隆坡': (3.1390, 101.6869),
            '槟城': (5.4141, 100.3288),
            # 越南
            '河内': (21.0285, 105.8542),
            '胡志明市': (10.8231, 106.6297),
            # 印尼
            '雅加达': (-6.2088, 106.8456),
            '巴厘岛': (-8.4095, 115.1889),
            # 欧洲
            '巴黎': (48.8566, 2.3522),
            '伦敦': (51.5074, -0.1278),
            '罗马': (41.9028, 12.4964),
            '巴塞罗那': (41.3851, 2.1734),
            '阿姆斯特丹': (52.3676, 4.9041),
            '布拉格': (50.0755, 14.4378),
            '维也纳': (48.2082, 16.3738),
            '雅典': (37.9838, 23.7275),
            # 美国
            '纽约': (40.7128, -74.0060),
            '洛杉矶': (34.0522, -118.2437),
            '旧金山': (37.7749, -122.4194),
            '拉斯维加斯': (36.1699, -115.1398),
            '夏威夷': (21.3099, -157.8581),
            # 加拿大
            '多伦多': (43.6532, -79.3832),
            '温哥华': (49.2827, -123.1207),
            # 澳大利亚
            '悉尼': (-33.8688, 151.2093),
            '墨尔本': (-37.8136, 144.9631),
            # 中国
            '北京': (39.9042, 116.4074),
            '上海': (31.2304, 121.4737),
            '广州': (23.1291, 113.2644),
            '深圳': (22.5431, 114.0579),
            '成都': (30.5728, 104.0668),
            '西安': (34.3416, 108.9398),
            '杭州': (30.2741, 120.1551),
            '厦门': (24.4798, 118.0819),
            '香港': (22.3193, 114.1694),
            '澳门': (22.1987, 113.5439),
            '台北': (25.0330, 121.5654),
        }

    def get_current_weather(self, city: str) -> Dict[str, Any]:
        """
        获取城市当前天气

        Args:
            city: 城市名称

        Returns:
            天气数据
        """
        logger.info(f"获取 {city} 的天气信息...")

        if city not in self.city_coordinates:
            logger.warning(f"未找到 {city} 的坐标信息")
            return {'error': f'未找到城市 {city} 的坐标'}

        lat, lon = self.city_coordinates[city]

        # API参数
        params = {
            'latitude': lat,
            'longitude': lon,
            'current': 'temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m',
            'timezone': 'auto'
        }

        response = self._get_page(self.weather_api, params=params)
        if not response:
            return {'error': '获取天气数据失败'}

        data = response.json()

        # 解析天气代码
        weather_code = data.get('current', {}).get('weather_code', 0)
        weather_description = self._get_weather_description(weather_code)

        weather_info = {
            'city': city,
            'temperature': data.get('current', {}).get('temperature_2m'),
            'humidity': data.get('current', {}).get('relative_humidity_2m'),
            'weather': weather_description,
            'wind_speed': data.get('current', {}).get('wind_speed_10m'),
            'unit': '°C'
        }

        return weather_info

    def get_weather_forecast(self, city: str, days: int = 7) -> List[Dict[str, Any]]:
        """
        获取城市天气预报

        Args:
            city: 城市名称
            days: 预报天数（最多7天）

        Returns:
            天气预报列表
        """
        logger.info(f"获取 {city} 的 {days} 天天气预报...")

        if city not in self.city_coordinates:
            logger.warning(f"未找到 {city} 的坐标信息")
            return []

        lat, lon = self.city_coordinates[city]

        # API参数
        params = {
            'latitude': lat,
            'longitude': lon,
            'daily': 'temperature_2m_max,temperature_2m_min,weather_code,precipitation_sum',
            'timezone': 'auto',
            'forecast_days': days
        }

        response = self._get_page(self.weather_api, params=params)
        if not response:
            return []

        data = response.json()
        daily = data.get('daily', {})

        forecasts = []
        for i in range(len(daily.get('time', []))):
            weather_code = daily.get('weather_code', [0])[i]
            forecast = {
                'date': daily.get('time', [])[i],
                'max_temp': daily.get('temperature_2m_max', [])[i],
                'min_temp': daily.get('temperature_2m_min', [])[i],
                'weather': self._get_weather_description(weather_code),
                'precipitation': daily.get('precipitation_sum', [])[i]
            }
            forecasts.append(forecast)

        return forecasts

    def _get_weather_description(self, code: int) -> str:
        """
        将天气代码转换为描述

        Args:
            code: WMO天气代码

        Returns:
            天气描述
        """
        weather_codes = {
            0: '晴朗',
            1: '大部分晴朗',
            2: '部分多云',
            3: '阴天',
            45: '雾',
            48: '雾凇',
            51: '毛毛雨',
            53: '中等毛毛雨',
            55: '大毛毛雨',
            61: '小雨',
            63: '中雨',
            65: '大雨',
            80: '阵雨',
            81: '中阵雨',
            82: '暴雨',
            95: '雷雨',
            96: '雷暴伴冰雹',
            99: '强雷暴'
        }
        return weather_codes.get(code, '未知')

    def scrape(self, cities: List[str] = None) -> Dict[str, Any]:
        """
        执行爬取任务

        Args:
            cities: 城市列表

        Returns:
            爬取结果
        """
        if cities is None:
            cities = ['东京', '巴黎', '北京']

        weather_data = {}
        for city in cities:
            current = self.get_current_weather(city)
            forecast = self.get_weather_forecast(city, days=3)

            weather_data[city] = {
                'current': current,
                'forecast': forecast
            }

        return {
            'success': True,
            'count': len(weather_data),
            'data': weather_data
        }


# 使用示例
if __name__ == '__main__':
    scraper = WeatherScraper()
    result = scraper.scrape(['东京', '巴黎'])
    print(f"成功获取天气数据: {result['count']} 个城市")
