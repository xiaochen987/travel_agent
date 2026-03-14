from __future__ import annotations

from travel_agent.tools.base import BaseTool


class DestinationSearchTool(BaseTool):
    """目的地搜索工具 - 模拟目的地推荐"""
    name = "destination_search"
    description = "搜索目的地信息，包括景点、美食、文化、最佳旅行时间等"

    def invoke(self, args: dict) -> dict:
        destination = args.get("destination", "").lower()
        preferences = args.get("preferences", [])

        # 京都
        if "京都" in destination or "kyoto" in destination:
            return {
                "destination": "京都",
                "country": "日本",
                "best_season": "3-4月樱花季、11月红叶季",
                "must_visit": [
                    {
                        "name": "清水寺",
                        "type": "历史文化",
                        "duration": "2-3小时",
                        "ticket": "400日元",
                        "highlight": "世界遗产，俯瞰京都全景"
                    },
                    {
                        "name": "金阁寺",
                        "type": "历史文化",
                        "duration": "1-2小时",
                        "ticket": "500日元",
                        "highlight": "贴满金箔的禅宗寺庙"
                    },
                    {
                        "name": "伏见稻荷大社",
                        "type": "历史文化",
                        "duration": "2-3小时",
                        "ticket": "免费",
                        "highlight": "千本鸟居，网红打卡地"
                    },
                    {
                        "name": "岚山竹林",
                        "type": "自然风光",
                        "duration": "2小时",
                        "ticket": "免费",
                        "highlight": "清幽竹林与小火车"
                    },
                    {
                        "name": "祇园",
                        "type": "文化体验",
                        "duration": "傍晚1-2小时",
                        "ticket": "免费",
                        "highlight": "艺伎文化发源地，傍晚偶遇艺伎"
                    }
                ],
                "hidden_gems": [
                    {
                        "name": "锦市场",
                        "type": "美食",
                        "description": "京都的厨房，当地小吃集中地"
                    },
                    {
                        "name": "哲学之道",
                        "type": "散步",
                        "description": "樱花道，小众清静"
                    },
                    {
                        "name": "二条城",
                        "type": "历史",
                        "description": "德川家康在京都的寓所"
                    }
                ],
                "food": [
                    {"name": "怀石料理", "price": "5000-15000日元", "description": "精致日式套餐"},
                    {"name": "抹茶甜点", "price": "500-1000日元", "description": "抹茶冰淇淋、蕨饼"},
                    {"name": "汤豆腐", "price": "1500-3000日元", "description": "京都素食代表"},
                    {"name": "京都拉面", "price": "800-1200日元", "description": "清淡风味"}
                ],
                "transport": {
                    "city": "JR山阴线贯穿主要景点，一日券800日元",
                    "airport": "关西国际机场-京都：JR特急75分钟，1330日元"
                },
                "accommodation": [
                    {"area": "京都站附近", "price": "600-1200元/晚", "pros": "交通便利"},
                    {"area": "祇园/河原町", "price": "800-1500元/晚", "pros": "古都氛围"}
                ],
                "daily_budget": {
                    "budget": "500-800元/天",
                    "mid": "800-1200元/天",
                    "comfort": "1200-2000元/天"
                },
                "tips": [
                    "樱花季（3月底-4月初）和红叶季（11月中-12月初）人流量大，需提前预订",
                    "京都很多景点下午5点关门，建议早起",
                    "寺庙内禁止拍照，请尊重规定"
                ]
            }

        # 马尔代夫
        elif "马尔代夫" in destination or "maldives" in destination:
            return {
                "destination": "马尔代夫",
                "country": "马尔代夫",
                "best_season": "11月-次年4月（旱季）",
                "island_recommendations": [
                    {
                        "name": "索尼娃贾尼岛",
                        "type": "豪华",
                        "water_villa": "是",
                        "price": "5000-8000元/晚",
                        "meals": "一价全包",
                        "pros": ["超大水屋", "滑梯入海", "私密性好"],
                        "suit_for": "蜜月、奢华体验"
                    },
                    {
                        "name": "波杜希蒂岛",
                        "type": "中高端",
                        "water_villa": "是",
                        "price": "3000-5000元/晚",
                        "meals": "早晚餐包",
                        "pros": ["性价比高", "浮潜环境好", "服务好"],
                        "suit_for": "蜜月、家庭"
                    },
                    {
                        "name": "居民岛马富士",
                        "type": "经济",
                        "water_villa": "否",
                        "price": "500-1000元/晚",
                        "meals": "自理",
                        "pros": ["价格便宜", "体验当地生活"],
                        "suit_for": "预算有限的独行客"
                    }
                ],
                "activities": [
                    {"name": "水上屋住宿", "description": "直接下海浮潜"},
                    {"name": "沙洲野餐", "description": "私人沙洲浪漫午餐"},
                    {"name": "日落巡航", "description": "看海豚、日落"},
                    {"name": "浮潜/深潜", "description": "看珊瑚、热带鱼、海龟"}
                ],
                "budget": {
                    "budget": "1.5万-2万/人（5天4晚）",
                    "mid": "2万-3万/人（5天4晚）",
                    "luxury": "3万-5万/人（5天4晚）"
                },
                "transport": {
                    "international": "国内-马累机场（往返机票6000-10000元）",
                    "transfer": "水上飞机/快艇上岛（200-800美元）"
                },
                "tips": [
                    "防晒（紫外线超强）",
                    "尊重穆斯林文化（马累市区着装得体）",
                    "水上飞机仅白天运营（16:00前），注意航班时间",
                    "提前6个月预订可省20%-30%"
                ]
            }

        # 成都
        elif "成都" in destination or "chengdu" in destination:
            return {
                "destination": "成都",
                "country": "中国",
                "best_season": "3-6月、9-11月",
                "must_visit": [
                    {
                        "name": "大熊猫基地",
                        "type": "自然",
                        "duration": "3-4小时",
                        "ticket": "58元",
                        "highlight": "看花花等网红熊猫，建议早8点前到",
                        "child_friendly": "是"
                    },
                    {
                        "name": "宽窄巷子",
                        "type": "文化",
                        "duration": "2-3小时",
                        "ticket": "免费",
                        "highlight": "清朝古街道，小吃、手工艺"
                    },
                    {
                        "name": "锦里",
                        "type": "文化",
                        "duration": "2-3小时",
                        "ticket": "免费",
                        "highlight": "三国文化主题，夜景很美"
                    },
                    {
                        "name": "春熙路/太古里",
                        "type": "购物",
                        "duration": "半天",
                        "ticket": "免费",
                        "highlight": "购物、美食、时尚"
                    },
                    {
                        "name": "都江堰-青城山",
                        "type": "历史+自然",
                        "duration": "1天",
                        "ticket": "180元",
                        "highlight": "世界遗产，一日游",
                        "child_friendly": "是"
                    }
                ],
                "food": [
                    {"name": "火锅", "price": "80-150元/人", "description": "成都必吃", "child_friendly": "可选择清汤"},
                    {"name": "串串", "price": "50-80元/人", "description": "街边小吃"},
                    {"name": "担担面", "price": "15-25元", "description": "经典面食"},
                    {"name": "夫妻肺片", "price": "30-50元", "description": "经典凉菜"},
                    {"name": "麻婆豆腐", "price": "25-40元", "description": "经典川菜"},
                    {"name": "兔头", "price": "10-15元/个", "description": "敢吃的话"}
                ],
                "accommodation": [
                    {"area": "春熙路/太古里", "price": "400-800元/晚", "pros": "便利"},
                    {"area": "宽窄巷子", "price": "500-1000元/晚", "pros": "文艺"},
                    {"area": "文殊院", "price": "300-600元/晚", "pros": "安静"}
                ],
                "daily_budget": {
                    "budget": "400-600元/天",
                    "mid": "600-1000元/天",
                    "comfort": "1000-1500元/天"
                },
                "tips": [
                    "慢节奏，找茶馆喝茶、掏耳朵，体验成都生活",
                    "大熊猫基地早去，熊猫下午睡觉",
                    "火锅微辣也辣，不能吃辣的朋友点鸳鸯锅",
                    "成都美食集中在锦里、宽窄巷子、春熙路"
                ]
            }

        # 默认返回通用信息
        else:
            return {
                "destination": destination,
                "status": "需要更多信息",
                "suggestion": f"请提供更具体的目的地名称，我可以提供详细的旅行建议。"
            }
