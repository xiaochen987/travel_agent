"""
爬虫运行器
统一管理和执行所有爬虫任务
"""

import json
from typing import Dict, List, Any
from pathlib import Path
from .visa_scraper import VisaScraper
from .attraction_scraper import AttractionScraper
from .weather_scraper import WeatherScraper
from .exchange_rate_scraper import ExchangeRateScraper
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ScraperRunner:
    """爬虫运行器"""

    def __init__(self, output_dir: str = 'data/scraped'):
        """
        初始化爬虫运行器

        Args:
            output_dir: 数据输出目录
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # 初始化所有爬虫
        self.scrapers = {
            'visa': VisaScraper(),
            'attraction': AttractionScraper(),
            'weather': WeatherScraper(),
            'exchange_rate': ExchangeRateScraper()
        }

    def run_all(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """
        运行所有爬虫

        Args:
            config: 爬虫配置
                {
                    'visa': {'countries': ['日本', '韩国']},
                    'attraction': {'cities': ['东京', '巴黎']},
                    'weather': {'cities': ['东京', '北京']},
                    'exchange_rate': {'countries': ['日本', '泰国']}
                }

        Returns:
            所有爬虫的结果
        """
        results = {}

        # 爬取签证政策
        if 'visa' in config:
            logger.info("=" * 50)
            logger.info("开始爬取签证政策...")
            visa_config = config['visa']
            visa_result = self.scrapers['visa'].scrape(visa_config.get('countries'))
            self._save_result('visa_policies.json', visa_result)
            results['visa'] = visa_result

        # 爬取景点信息
        if 'attraction' in config:
            logger.info("=" * 50)
            logger.info("开始爬取景点信息...")
            attraction_config = config['attraction']
            attraction_result = self.scrapers['attraction'].scrape(attraction_config.get('cities'))
            self._save_result('attractions.json', attraction_result)
            results['attraction'] = attraction_result

        # 爬取天气数据
        if 'weather' in config:
            logger.info("=" * 50)
            logger.info("开始爬取天气数据...")
            weather_config = config['weather']
            weather_result = self.scrapers['weather'].scrape(weather_config.get('cities'))
            self._save_result('weather.json', weather_result)
            results['weather'] = weather_result

        # 爬取汇率数据
        if 'exchange_rate' in config:
            logger.info("=" * 50)
            logger.info("开始爬取汇率数据...")
            exchange_config = config['exchange_rate']
            exchange_result = self.scrapers['exchange_rate'].scrape(exchange_config.get('countries'))
            self._save_result('exchange_rates.json', exchange_result)
            results['exchange_rate'] = exchange_result

        logger.info("=" * 50)
        logger.info("所有爬虫任务完成！")

        return results

    def run_single(self, scraper_type: str, **kwargs) -> Dict[str, Any]:
        """
        运行单个爬虫

        Args:
            scraper_type: 爬虫类型 (visa/attraction/weather/exchange_rate)
            **kwargs: 传给爬虫的参数

        Returns:
            爬虫结果
        """
        if scraper_type not in self.scrapers:
            logger.error(f"不支持的爬虫类型: {scraper_type}")
            return {'success': False, 'error': f'不支持的爬虫类型: {scraper_type}'}

        logger.info(f"运行 {scraper_type} 爬虫...")

        scraper = self.scrapers[scraper_type]
        result = scraper.scrape(**kwargs)

        # 保存结果
        filename = f"{scraper_type}_result.json"
        self._save_result(filename, result)

        return result

    def _save_result(self, filename: str, data: Any):
        """保存爬取结果"""
        filepath = self.output_dir / filename
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        logger.info(f"结果已保存: {filepath}")


# 使用示例
if __name__ == '__main__':
    # 配置要爬取的内容
    config = {
        'visa': {
            'countries': ['日本', '韩国', '泰国', '新加坡']
        },
        'attraction': {
            'cities': ['东京', '大阪', '京都']
        },
        'weather': {
            'cities': ['东京', '北京', '上海']
        },
        'exchange_rate': {
            'countries': ['日本', '泰国', '新加坡', '美国']
        }
    }

    # 运行所有爬虫
    runner = ScraperRunner()
    results = runner.run_all(config)

    print("\n爬取完成！")
    print(f"- 签证政策: {results['visa']['count']} 个国家")
    print(f"- 景点信息: {results['attraction']['count']} 个景点")
    print(f"- 天气数据: {results['weather']['count']} 个城市")
    print(f"- 汇率数据: {len(results['exchange_rate']['data']['rates'])} 种货币")
