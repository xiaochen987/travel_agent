"""
汇率和物价数据爬虫
获取实时汇率和目的地消费水平信息
"""

from typing import Dict, List, Any
from .base_scraper import BaseScraper
import logging

logger = logging.getLogger(__name__)


class ExchangeRateScraper(BaseScraper):
    """汇率数据爬虫"""

    def __init__(self):
        super().__init__(delay_range=(1, 2))

        # 使用免费的汇率API
        self.exchange_rate_api = 'https://api.exchangerate-api.com/v4/latest/'

        # 常用货币代码 - 扩展版本
        self.currencies = {
            'CNY': '人民币',
            'USD': '美元',
            'JPY': '日元',
            'EUR': '欧元',
            'GBP': '英镑',
            'KRW': '韩元',
            'THB': '泰铢',
            'SGD': '新加坡元',
            'HKD': '港币',
            'TWD': '台币',
            'MYR': '马来西亚林吉特',
            'VND': '越南盾',
            'IDR': '印尼盾',
            'AUD': '澳元',
            'CAD': '加元',
            'CHF': '瑞士法郎',
            'NZD': '新西兰元',
        }

        # 各国物价参考数据（示例数据，实际可从numbeo.com等网站爬取）- 扩展版本
        self.cost_of_living = {
            '日本': {
                'currency': 'JPY',
                'meal_cheap': 1000,
                'meal_restaurant': 3000,
                'coffee': 400,
                'water': 120,
                'public_transport': 170,
                'monthly_pass': 10000,
                'hotel_budget': 8000,
                'hotel_mid': 15000,
                'hotel_luxury': 30000,
            },
            '泰国': {
                'currency': 'THB',
                'meal_cheap': 60,
                'meal_restaurant': 300,
                'coffee': 60,
                'water': 15,
                'public_transport': 16,
                'monthly_pass': 1200,
                'hotel_budget': 800,
                'hotel_mid': 2000,
                'hotel_luxury': 5000,
            },
            '新加坡': {
                'currency': 'SGD',
                'meal_cheap': 8,
                'meal_restaurant': 15,
                'coffee': 5,
                'water': 2,
                'public_transport': 2,
                'monthly_pass': 120,
                'hotel_budget': 80,
                'hotel_mid': 180,
                'hotel_luxury': 400,
            },
            '韩国': {
                'currency': 'KRW',
                'meal_cheap': 7000,
                'meal_restaurant': 15000,
                'coffee': 4500,
                'water': 1000,
                'public_transport': 1400,
                'monthly_pass': 55000,
                'hotel_budget': 50000,
                'hotel_mid': 120000,
                'hotel_luxury': 250000,
            },
            '马来西亚': {
                'currency': 'MYR',
                'meal_cheap': 15,
                'meal_restaurant': 30,
                'coffee': 12,
                'water': 2,
                'public_transport': 2,
                'monthly_pass': 100,
                'hotel_budget': 100,
                'hotel_mid': 250,
                'hotel_luxury': 500,
            },
            '越南': {
                'currency': 'VND',
                'meal_cheap': 40000,
                'meal_restaurant': 150000,
                'coffee': 25000,
                'water': 10000,
                'public_transport': 7000,
                'monthly_pass': 300000,
                'hotel_budget': 400000,
                'hotel_mid': 800000,
                'hotel_luxury': 2000000,
            },
            '美国': {
                'currency': 'USD',
                'meal_cheap': 15,
                'meal_restaurant': 30,
                'coffee': 5,
                'water': 2,
                'public_transport': 2.5,
                'monthly_pass': 70,
                'hotel_budget': 80,
                'hotel_mid': 150,
                'hotel_luxury': 300,
            },
            '英国': {
                'currency': 'GBP',
                'meal_cheap': 10,
                'meal_restaurant': 25,
                'coffee': 3.5,
                'water': 1.5,
                'public_transport': 2.5,
                'monthly_pass': 70,
                'hotel_budget': 70,
                'hotel_mid': 140,
                'hotel_luxury': 300,
            },
            '法国': {
                'currency': 'EUR',
                'meal_cheap': 12,
                'meal_restaurant': 25,
                'coffee': 3,
                'water': 2,
                'public_transport': 2,
                'monthly_pass': 75,
                'hotel_budget': 80,
                'hotel_mid': 160,
                'hotel_luxury': 350,
            },
            '澳大利亚': {
                'currency': 'AUD',
                'meal_cheap': 18,
                'meal_restaurant': 35,
                'coffee': 5,
                'water': 3,
                'public_transport': 4,
                'monthly_pass': 150,
                'hotel_budget': 120,
                'hotel_mid': 200,
                'hotel_luxury': 400,
            },
            '印度尼西亚': {
                'currency': 'IDR',
                'meal_cheap': 30000,
                'meal_restaurant': 100000,
                'coffee': 25000,
                'water': 5000,
                'public_transport': 4000,
                'monthly_pass': 200000,
                'hotel_budget': 300000,
                'hotel_mid': 700000,
                'hotel_luxury': 2000000,
            },
        }

    def get_exchange_rate(self, base_currency: str = 'CNY') -> Dict[str, float]:
        """
        获取汇率

        Args:
            base_currency: 基准货币

        Returns:
            汇率字典
        """
        logger.info(f"获取 {base_currency} 汇率...")

        url = f"{self.exchange_rate_api}{base_currency}"
        response = self._get_page(url)

        if not response:
            return {'error': '获取汇率失败'}

        data = response.json()
        rates = data.get('rates', {})

        # 只返回常用货币
        common_rates = {currency: rates.get(currency) for currency in self.currencies.keys()}

        return common_rates

    def convert_currency(self, amount: float, from_currency: str, to_currency: str) -> float:
        """
        货币转换

        Args:
            amount: 金额
            from_currency: 源货币
            to_currency: 目标货币

        Returns:
            转换后的金额
        """
        rates = self.get_exchange_rate(from_currency)

        if to_currency in rates:
            return amount * rates[to_currency]
        else:
            logger.warning(f"不支持的货币: {to_currency}")
            return amount

    def get_cost_of_living(self, country: str) -> Dict[str, Any]:
        """
        获取国家物价水平

        Args:
            country: 国家名称

        Returns:
            物价信息
        """
        logger.info(f"获取 {country} 的物价信息...")

        if country not in self.cost_of_living:
            logger.warning(f"暂无 {country} 的物价数据")
            return {}

        cost_data = self.cost_of_living[country].copy()
        currency = cost_data['currency']

        # 转换为人民币
        cny_rate = self.get_exchange_rate('CNY')
        if currency in cny_rate:
            rate_to_cny = 1 / cny_rate[currency]

            cost_data['in_cny'] = {}
            for key, value in cost_data.items():
                if key != 'currency' and isinstance(value, (int, float)):
                    cost_data['in_cny'][key] = round(value * rate_to_cny, 2)

        return cost_data

    def scrape(self, countries: List[str] = None) -> Dict[str, Any]:
        """
        执行爬取任务

        Args:
            countries: 国家列表

        Returns:
            爬取结果
        """
        if countries is None:
            countries = ['日本', '泰国', '新加坡', '美国']

        # 获取汇率
        exchange_rates = self.get_exchange_rate('CNY')

        # 获取各国物价
        cost_data = {}
        for country in countries:
            cost_data[country] = self.get_cost_of_living(country)

        return {
            'success': True,
            'exchange_rates': exchange_rates,
            'cost_of_living': cost_data,
            'data': {
                'rates': exchange_rates,
                'living_costs': cost_data
            }
        }


# 使用示例
if __name__ == '__main__':
    scraper = ExchangeRateScraper()
    result = scraper.scrape(['日本', '泰国'])
    print(f"汇率: {result['exchange_rates']}")
    print(f"物价: {result['cost_of_living']}")
