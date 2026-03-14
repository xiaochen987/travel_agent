from __future__ import annotations

from travel_agent.tools.base import BaseTool


class VisaQueryTool(BaseTool):
    """签证查询工具"""
    name = "visa_query"
    description = "查询目的地签证政策、要求和办理流程"

    def invoke(self, args: dict) -> dict:
        destination = args.get("destination", "").lower()
        citizenship = args.get("citizenship", "中国")

        if citizenship != "中国":
            return {
                "status": "暂不支持",
                "message": "目前仅支持查询中国公民的签证信息"
            }

        # 日本签证
        if "日本" in destination or "japan" in destination:
            return {
                "destination": "日本",
                "visa_required": "是",
                "visa_types": [
                    {
                        "type": "单次旅游签证",
                        "stay_duration": "15天",
                        "validity": "3个月",
                        "requirements": [
                            "在职证明",
                            "银行流水5万+",
                            "营业执照",
                            "行程单",
                            "酒店预订单"
                        ],
                        "processing_time": "5-7个工作日",
                        "cost": "200元（签证费）+ 服务费"
                    },
                    {
                        "type": "三年多次签证",
                        "stay_duration": "30天",
                        "validity": "3年",
                        "requirements": [
                            "年收入10万+",
                            "上述单次签证材料"
                        ],
                        "processing_time": "5-7个工作日",
                        "cost": "200元（签证费）+ 服务费"
                    },
                    {
                        "type": "五年多次签证",
                        "stay_duration": "90天",
                        "validity": "5年",
                        "requirements": [
                            "年收入50万+",
                            "上述单次签证材料"
                        ],
                        "processing_time": "5-7个工作日",
                        "cost": "200元（签证费）+ 服务费"
                    }
                ],
                "important_notes": [
                    "必须通过指定旅行社办理，个人不能直接申请",
                    "2025年政策：放宽东北三省居民签证要求"
                ]
            }

        # 申根签证
        elif any(c in destination for c in ["法国", "德国", "意大利", "西班牙", "europe"]):
            return {
                "destination": "申根区",
                "visa_required": "是",
                "coverage": "27个欧洲国家",
                "visa_types": [
                    {
                        "type": "旅游签证",
                        "stay_duration": "最多90天",
                        "validity": "根据申请",
                        "requirements": [
                            "护照（有效期6个月+）",
                            "照片",
                            "申请表",
                            "旅行保险（保额3万欧元）",
                            "机票酒店预订单",
                            "行程单",
                            "银行流水3-5万",
                            "在职证明",
                            "营业执照"
                        ],
                        "processing_time": "7-15个工作日",
                        "cost": "80欧元（签证费）+ 服务费"
                    }
                ],
                "application_rules": [
                    "向主要目的地国家申请",
                    "停留天数最多的国家",
                    "如果停留天数相同，向入境国申请"
                ],
                "important_notes": [
                    "首次申请建议预留充分时间，旺季可能更久",
                    "英国、爱尔兰、土耳其等有单独签证要求"
                ]
            }

        # 泰国（免签）
        elif "泰国" in destination or "thailand" in destination:
            return {
                "destination": "泰国",
                "visa_required": "否（免签）",
                "visa_free_policy": {
                    "stay_duration": "30天",
                    "purpose": "旅游、商务、探亲",
                    "requirements": [
                        "护照有效期6个月+",
                        "返程机票（可能抽查）",
                        "酒店预订单（可能抽查）"
                    ]
                },
                "important_notes": [
                    "2025年中泰互免签证",
                    "免签不等于入境保证，海关仍有权拒绝入境",
                    "如需延长停留，可申请落地签或旅游签"
                ]
            }

        # 新加坡（免签）
        elif "新加坡" in destination or "singapore" in destination:
            return {
                "destination": "新加坡",
                "visa_required": "否（免签）",
                "visa_free_policy": {
                    "stay_duration": "30天",
                    "purpose": "旅游、商务、探亲",
                    "requirements": [
                        "护照有效期6个月+",
                        "往返机票",
                        "酒店预订单或住宿证明",
                        "足够资金证明（可能抽查）",
                        "提前3天内在线提交入境卡"
                    ]
                },
                "important_notes": [
                    "2025年2月9日起免签",
                    "免签停留期可申请延长一次，最长60天",
                    "入境严查：口香糖、电子烟、禽肉等禁止"
                ]
            }

        # 马尔代夫（免签）
        elif "马尔代夫" in destination or "maldives" in destination:
            return {
                "destination": "马尔代夫",
                "visa_required": "否（免签）",
                "visa_free_policy": {
                    "stay_duration": "30天",
                    "purpose": "旅游",
                    "requirements": [
                        "护照有效期6个月+",
                        "返程机票",
                        "酒店预订单或岛屿预订确认",
                        "足够资金（可能抽查）"
                    ]
                },
                "important_notes": [
                    "落地免费签证30天",
                    "必须酒店预订确认才能入境",
                    "穆斯林国家，注意着装和行为"
                ]
            }

        # 美国
        elif "美国" in destination or "usa" in destination:
            return {
                "destination": "美国",
                "visa_required": "是",
                "visa_types": [
                    {
                        "type": "B1/B2签证（商务/旅游）",
                        "stay_duration": "最多6个月（海关决定）",
                        "validity": "10年",
                        "requirements": [
                            "填写DS-160表格",
                            "预约面签",
                            "护照",
                            "照片",
                            "在职证明",
                            "银行流水",
                            "行程单",
                            "房产证（可选，增加通过率）"
                        ],
                        "processing_time": "1-3个月（等待面签）+ 1周（护照处理）",
                        "cost": "160美元（签证费）"
                    }
                ],
                "application_tips": [
                    "提前3-4个月申请",
                    "诚实回答面签问题",
                    "展示国内约束力（工作、房产、家庭）",
                    "行程合理，资金充足"
                ],
                "important_notes": [
                    "签证通过不等于入境保证",
                    "入境时海关会审查停留目的",
                    "2025年加强社交媒体审查"
                ]
            }

        # 默认返回
        else:
            return {
                "destination": destination,
                "status": "暂无信息",
                "suggestion": "请提供具体国家名称，或查询该国驻华使馆官网获取最新签证信息"
            }
