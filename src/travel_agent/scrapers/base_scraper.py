"""
爬虫基类
提供通用的爬虫功能和工具方法
"""

import time
import random
from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional
import requests
from bs4 import BeautifulSoup
import json
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class BaseScraper(ABC):
    """爬虫基类"""

    def __init__(self, delay_range: tuple = (1, 3)):
        """
        初始化爬虫

        Args:
            delay_range: 请求间隔时间范围（秒），避免被反爬
        """
        self.delay_range = delay_range
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                          '(KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })

    def _random_delay(self):
        """随机延迟，避免请求过于频繁"""
        delay = random.uniform(*self.delay_range)
        time.sleep(delay)

    def _get_page(self, url: str, params: Optional[Dict] = None, retries: int = 3) -> Optional[requests.Response]:
        """
        获取网页内容，支持重试

        Args:
            url: 目标URL
            params: URL参数
            retries: 重试次数

        Returns:
            Response对象，失败返回None
        """
        for attempt in range(retries):
            try:
                response = self.session.get(url, params=params, timeout=10)
                response.raise_for_status()
                self._random_delay()
                return response
            except Exception as e:
                logger.warning(f"请求失败 (尝试 {attempt + 1}/{retries}): {e}")
                if attempt < retries - 1:
                    time.sleep(2 ** attempt)  # 指数退避
                else:
                    logger.error(f"请求最终失败: {url}")
                    return None

    def _parse_html(self, html: str) -> BeautifulSoup:
        """解析HTML"""
        return BeautifulSoup(html, 'html.parser')

    def _save_json(self, data: Any, filepath: str):
        """保存数据为JSON格式"""
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        logger.info(f"数据已保存到: {filepath}")

    def _load_json(self, filepath: str) -> Any:
        """加载JSON数据"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            logger.warning(f"文件不存在: {filepath}")
            return None

    @abstractmethod
    def scrape(self, *args, **kwargs) -> Dict[str, Any]:
        """
        执行爬取任务，子类必须实现

        Returns:
            爬取的数据字典
        """
        pass
