"""
旅游信息爬虫模块
支持爬取签证政策、景点信息、天气数据、汇率等旅游相关信息
"""

from .visa_scraper import VisaScraper
from .attraction_scraper import AttractionScraper
from .weather_scraper import WeatherScraper
from .exchange_rate_scraper import ExchangeRateScraper

__all__ = [
    'VisaScraper',
    'AttractionScraper',
    'WeatherScraper',
    'ExchangeRateScraper',
]
