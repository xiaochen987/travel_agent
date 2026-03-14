"""
构建旅游知识库
整合所有爬取的数据和手动整理的知识
"""

import json
from pathlib import Path
import sys

# 添加项目路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.travel_agent.scrapers.visa_knowledge_base import get_all_visa_policies
from src.travel_agent.scrapers.travel_tips_data import get_all_travel_tips


def build_knowledge_base():
    """构建完整的旅游知识库"""

    print("=" * 60)
    print("开始构建旅游知识库...")
    print("=" * 60)

    knowledge_base = {
        "version": "1.0",
        "last_updated": "2025-03-11",
        "data": {}
    }

    # 1. 加载签证政策
    print("\n[1/5] 加载签证政策...")
    visa_policies = get_all_visa_policies()
    knowledge_base["data"]["visa_policies"] = visa_policies
    print(f"      - 已加载 {len(visa_policies)} 个国家的签证政策")

    # 2. 加载旅游贴士
    print("\n[2/5] 加载旅游贴士...")
    travel_tips = get_all_travel_tips()
    knowledge_base["data"]["travel_tips"] = travel_tips
    print(f"      - 已加载 {len(travel_tips)} 个地区的旅游贴士")

    # 3. 加载天气数据
    print("\n[3/5] 加载天气数据...")
    weather_file = project_root / "data/scraped/massive/weather.json"
    if weather_file.exists():
        with open(weather_file, 'r', encoding='utf-8') as f:
            weather_data = json.load(f)
        knowledge_base["data"]["weather"] = weather_data["data"]
        print(f"      - 已加载 {len(weather_data['data'])} 个城市的天气数据")
    else:
        print("      - 天气数据文件不存在，跳过")

    # 4. 加载景点数据
    print("\n[4/5] 加载景点数据...")
    attractions_file = project_root / "data/scraped/massive/attractions.json"
    if attractions_file.exists():
        with open(attractions_file, 'r', encoding='utf-8') as f:
            attractions_data = json.load(f)
        knowledge_base["data"]["attractions"] = attractions_data["data"]
        total_attractions = sum(len(v) for v in attractions_data["data"].values())
        print(f"      - 已加载 {total_attractions} 个景点（{len(attractions_data['data'])} 个城市）")
    else:
        print("      - 景点数据文件不存在，跳过")

    # 5. 加载汇率物价数据
    print("\n[5/5] 加载汇率物价数据...")
    exchange_file = project_root / "data/scraped/massive/exchange_rates.json"
    if exchange_file.exists():
        with open(exchange_file, 'r', encoding='utf-8') as f:
            exchange_data = json.load(f)
        knowledge_base["data"]["exchange_rates"] = exchange_data["data"]
        print(f"      - 已加载 {len(exchange_data['data']['rates'])} 种货币汇率")
        print(f"      - 已加载 {len(exchange_data['data']['living_costs'])} 个国家物价数据")
    else:
        print("      - 汇率物价数据文件不存在，跳过")

    # 保存知识库
    output_dir = project_root / "data/knowledge"
    output_dir.mkdir(parents=True, exist_ok=True)

    knowledge_file = output_dir / "travel_knowledge_base.json"
    with open(knowledge_file, 'w', encoding='utf-8') as f:
        json.dump(knowledge_base, f, ensure_ascii=False, indent=2)

    print("\n" + "=" * 60)
    print(f"知识库构建完成！")
    print(f"文件位置: {knowledge_file}")
    print("=" * 60)

    # 打印统计信息
    print("\n数据统计:")
    print(f"  - 签证政策: {len(visa_policies)} 个国家")
    print(f"  - 旅游贴士: {len(travel_tips)} 个地区")
    if "weather" in knowledge_base["data"]:
        print(f"  - 天气数据: {len(knowledge_base['data']['weather'])} 个城市")
    if "attractions" in knowledge_base["data"]:
        total = sum(len(v) for v in knowledge_base['data']['attractions'].values())
        print(f"  - 景点数据: {total} 个景点")
    if "exchange_rates" in knowledge_base["data"]:
        print(f"  - 汇率数据: {len(knowledge_base['data']['exchange_rates']['rates'])} 种货币")
        print(f"  - 物价数据: {len(knowledge_base['data']['exchange_rates']['living_costs'])} 个国家")


if __name__ == '__main__':
    build_knowledge_base()
