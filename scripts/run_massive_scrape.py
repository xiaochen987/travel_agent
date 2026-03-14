"""
大规模数据爬取脚本
爬取大量旅游数据用于构建知识库
"""

import sys
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.travel_agent.scrapers.scraper_runner import ScraperRunner


def scrape_massive_data():
    """大规模爬取数据"""

    print("=" * 60)
    print("开始大规模爬取旅游数据...")
    print("=" * 60)

    # 配置大量数据
    config = {
        # 天气数据 - 所有支持的城市
        'weather': {
            'cities': [
                # 日本
                '东京', '大阪', '京都', '北海道', '福冈', '冲绳', '名古屋',
                # 韩国
                '首尔', '釜山', '济州',
                # 东南亚
                '曼谷', '清迈', '普吉', '芭提雅', '新加坡',
                '吉隆坡', '槟城', '河内', '胡志明市', '雅加达', '巴厘岛',
                # 欧洲
                '巴黎', '伦敦', '罗马', '巴塞罗那', '阿姆斯特丹', '布拉格', '维也纳', '雅典',
                # 美国
                '纽约', '洛杉矶', '旧金山', '拉斯维加斯', '夏威夷',
                # 加拿大
                '多伦多', '温哥华',
                # 澳大利亚
                '悉尼', '墨尔本',
                # 中国
                '北京', '上海', '广州', '深圳', '成都', '西安', '杭州', '厦门', '香港', '澳门', '台北',
            ]
        },

        # 汇率物价 - 所有国家
        'exchange_rate': {
            'countries': [
                '日本', '韩国', '泰国', '新加坡', '马来西亚', '越南',
                '美国', '英国', '法国', '澳大利亚', '印度尼西亚'
            ]
        },

        # 景点信息 - 主要旅游城市
        'attraction': {
            'cities': [
                # 日本
                '东京', '大阪', '京都', '北海道',
                # 韩国
                '首尔', '釜山', '济州',
                # 东南亚
                '曼谷', '清迈', '普吉', '新加坡',
                '吉隆坡', '河内', '胡志明市', '雅加达', '巴厘岛',
                # 欧洲
                '巴黎', '伦敦', '罗马', '巴塞罗那', '阿姆斯特丹',
                # 美国
                '纽约', '洛杉矶', '旧金山',
                # 澳大利亚
                '悉尼', '墨尔本',
            ]
        }
    }

    # 运行爬虫
    runner = ScraperRunner(output_dir='data/scraped/massive')
    results = runner.run_all(config)

    # 输出统计
    print("\n" + "=" * 60)
    print("爬取完成！数据统计:")
    print("=" * 60)

    if 'weather' in results:
        print(f"[OK] 天气数据: {results['weather']['count']} 个城市")

    if 'exchange_rate' in results:
        print(f"[OK] 汇率数据: {len(results['exchange_rate']['data']['rates'])} 种货币")
        print(f"[OK] 物价数据: {len(results['exchange_rate']['data']['living_costs'])} 个国家")

    if 'attraction' in results:
        print(f"[OK] 景点数据: {results['attraction']['count']} 个景点")

    print(f"\n所有数据已保存到: data/scraped/massive/")
    print("=" * 60)


if __name__ == '__main__':
    scrape_massive_data()
