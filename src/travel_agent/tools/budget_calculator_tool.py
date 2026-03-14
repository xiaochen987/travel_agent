from __future__ import annotations

from travel_agent.tools.base import BaseTool


class BudgetCalculatorTool(BaseTool):
    """旅行预算计算工具"""
    name = "budget_calculator"
    description = "计算旅行预算，包括机票、住宿、餐饮、交通、景点、购物等"

    def invoke(self, args: dict) -> dict:
        destination = args.get("destination", "")
        duration_days = args.get("duration_days", 5)
        travelers = args.get("travelers", 1)
        budget_level = args.get("budget_level", "mid")  # budget, mid, comfort

        # 根据目的地和天数计算预算
        daily_rates = {
            "京都": {"budget": 500, "mid": 800, "comfort": 1200},
            "马尔代夫": {"budget": 1500, "mid": 3000, "comfort": 5000},
            "成都": {"budget": 400, "mid": 700, "comfort": 1000},
            "巴黎": {"budget": 800, "mid": 1200, "comfort": 2000},
            "三亚": {"budget": 600, "mid": 1000, "comfort": 1800}
        }

        # 获取日均消费
        daily_rate = 600  # 默认
        for dest in daily_rates:
            if dest in destination:
                daily_rate = daily_rates[dest][budget_level]
                break

        # 计算总费用
        accommodation_daily = daily_rate * 0.35  # 住宿占35%
        food_daily = daily_rate * 0.25  # 餐饮占25%
        transport_daily = daily_rate * 0.20  # 交通占20%
        attraction_daily = daily_rate * 0.10  # 景点占10%
        shopping_daily = daily_rate * 0.10  # 购物占10%

        total_accommodation = accommodation_daily * duration_days * travelers
        total_food = food_daily * duration_days * travelers
        total_transport = transport_daily * duration_days * travelers
        total_attraction = attraction_daily * duration_days * travelers
        total_shopping = shopping_daily * duration_days * travelers

        subtotal = total_accommodation + total_food + total_transport + total_attraction + total_shopping

        # 国际机票估算
        flight_cost = 0
        if destination in ["京都", "日本"]:
            flight_cost = 3000 * travelers if budget_level == "budget" else 5000 * travelers
        elif destination in ["马尔代夫", "巴黎"]:
            flight_cost = 5000 * travelers if budget_level == "budget" else 8000 * travelers
        elif destination in ["成都", "三亚"]:
            flight_cost = 1000 * travelers if budget_level == "budget" else 2000 * travelers

        total_budget = subtotal + flight_cost

        # 生成预算明细
        return {
            "destination": destination,
            "duration_days": duration_days,
            "travelers": travelers,
            "budget_level": budget_level,
            "daily_spending": daily_rate,
            "breakdown": {
                "accommodation": {
                    "daily": round(accommodation_daily, 2),
                    "total": round(total_accommodation, 2),
                    "percentage": 35
                },
                "food": {
                    "daily": round(food_daily, 2),
                    "total": round(total_food, 2),
                    "percentage": 25
                },
                "transport": {
                    "daily": round(transport_daily, 2),
                    "total": round(total_transport, 2),
                    "percentage": 20
                },
                "attraction": {
                    "daily": round(attraction_daily, 2),
                    "total": round(total_attraction, 2),
                    "percentage": 10
                },
                "shopping": {
                    "daily": round(shopping_daily, 2),
                    "total": round(total_shopping, 2),
                    "percentage": 10
                }
            },
            "flight": {
                "included": flight_cost > 0,
                "cost": round(flight_cost, 2)
            },
            "total_budget": round(total_budget, 2),
            "budget_per_person": round(total_budget / travelers, 2),
            "emergency_fund": round(total_budget * 0.15, 2),
            "suggestions": [
                f"{'经济' if budget_level == 'budget' else '舒适'}出行，日均{daily_rate}元/人",
                "预留15%应急预算应对突发情况",
                "提前预订可节省10%-20%",
                "避开旺季可节省30%-50%"
            ]
        }
