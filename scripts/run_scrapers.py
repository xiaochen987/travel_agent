"""
爬虫脚本入口
可以直接运行此脚本来爬取旅游数据
"""

import sys
import argparse
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.travel_agent.scrapers.scraper_runner import ScraperRunner


def main():
    parser = argparse.ArgumentParser(description='旅游信息爬虫')
    parser.add_argument('--type', choices=['visa', 'attraction', 'weather', 'exchange_rate', 'all'],
                       default='all', help='要爬取的数据类型')
    parser.add_argument('--countries', nargs='+', default=['日本', '韩国', '泰国'],
                       help='国家列表（用于签证和汇率）')
    parser.add_argument('--cities', nargs='+', default=['东京', '巴黎', '北京'],
                       help='城市列表（用于景点和天气）')
    parser.add_argument('--output', default='data/scraped', help='输出目录')

    args = parser.parse_args()

    # 配置爬虫参数
    config = {}

    if args.type in ['visa', 'all']:
        config['visa'] = {'countries': args.countries}

    if args.type in ['attraction', 'all']:
        config['attraction'] = {'cities': args.cities}

    if args.type in ['weather', 'all']:
        config['weather'] = {'cities': args.cities}

    if args.type in ['exchange_rate', 'all']:
        config['exchange_rate'] = {'countries': args.countries}

    # 运行爬虫
    runner = ScraperRunner(output_dir=args.output)

    if args.type == 'all':
        results = runner.run_all(config)
    else:
        results = runner.run_single(args.type, **config.get(args.type, {}))

    print("\n[OK] 爬取完成！")
    print(f"[INFO] 结果保存在: {args.output}")


if __name__ == '__main__':
    main()
