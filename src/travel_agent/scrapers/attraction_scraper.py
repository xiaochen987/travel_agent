"""
景点信息爬虫
从携程、马蜂窝、TripAdvisor等获取景点信息
"""

import re
from typing import Dict, List, Any
from .base_scraper import BaseScraper
import logging

logger = logging.getLogger(__name__)


class AttractionScraper(BaseScraper):
    """景点信息爬虫"""

    def __init__(self):
        super().__init__(delay_range=(1, 2))

        # API和数据源配置
        self.api_sources = {
            'Wikivoyage': 'https://en.wikivoyage.org/w/api.php',
            'Wikipedia': 'https://zh.wikipedia.org/w/api.php',
        }

    def search_attractions_by_city(self, city: str) -> List[Dict[str, Any]]:
        """
        根据城市搜索景点信息

        Args:
            city: 城市名称

        Returns:
            景点列表
        """
        logger.info(f"搜索 {city} 的景点信息...")

        attractions = []

        # 使用Wikipedia API搜索景点
        wikipedia_data = self._search_wikipedia(city)
        attractions.extend(wikipedia_data)

        return attractions

    def _search_wikipedia(self, city: str) -> List[Dict[str, Any]]:
        """从Wikipedia获取景点信息"""
        attractions = []

        # 搜索参数
        params = {
            'action': 'query',
            'format': 'json',
            'list': 'search',
            'srsearch': f'{city} 景点 旅游',
            'srlimit': 10,
            'utf8': ''
        }

        response = self._get_page(self.api_sources['Wikipedia'], params=params)
        if response:
            data = response.json()

            for item in data.get('query', {}).get('search', []):
                attraction = {
                    'name': item.get('title', ''),
                    'city': city,
                    'description': item.get('snippet', '').replace('</span>', '').replace('<span class="searchmatch">', ''),
                    'source': 'Wikipedia',
                    'url': f"https://zh.wikipedia.org/wiki/{item.get('title', '')}"
                }
                attractions.append(attraction)

        return attractions

    def get_attraction_details(self, attraction_name: str, city: str) -> Dict[str, Any]:
        """
        获取景点详细信息

        Args:
            attraction_name: 景点名称
            city: 所在城市

        Returns:
            景点详细信息
        """
        logger.info(f"获取景点详情: {attraction_name}")

        details = {
            'name': attraction_name,
            'city': city,
            'description': '',
            'opening_hours': '',
            'ticket_price': '',
            'address': '',
            'tips': []
        }

        # 从Wikipedia获取详细信息
        params = {
            'action': 'query',
            'format': 'json',
            'titles': attraction_name,
            'prop': 'extracts|pageprops',
            'exintro': True,
            'explaintext': True
        }

        response = self._get_page(self.api_sources['Wikipedia'], params=params)
        if response:
            data = response.json()
            pages = data.get('query', {}).get('pages', {})

            for page_id, page_data in pages.items():
                if page_id != '-1':  # -1表示页面不存在
                    details['description'] = page_data.get('extract', '')

        return details

    def scrape(self, cities: List[str] = None) -> Dict[str, Any]:
        """
        执行爬取任务

        Args:
            cities: 城市列表

        Returns:
            爬取结果
        """
        if cities is None:
            cities = ['东京', '巴黎', '伦敦', '纽约', '北京']

        all_attractions = {}
        for city in cities:
            attractions = self.search_attractions_by_city(city)
            all_attractions[city] = attractions
            logger.info(f"找到 {len(attractions)} 个 {city} 的景点")

        return {
            'success': True,
            'count': sum(len(v) for v in all_attractions.values()),
            'data': all_attractions
        }


# 使用示例
if __name__ == '__main__':
    scraper = AttractionScraper()
    result = scraper.scrape(['东京', '巴黎'])
    print(f"成功爬取景点信息: {result['count']} 个")
