"""
出行助手 Web 应用
使用 Streamlit 构建的交互式界面
"""

from __future__ import annotations

import json
from pathlib import Path

import streamlit as st

from travel_agent.agent.react import CustomReActAgent
from travel_agent.config import CONFIG_DIR, load_yaml
from travel_agent.memory.hybrid_rag import HybridRAGMemory
from travel_agent.schemas import TaskContext
from travel_agent.tools.registry import ToolRegistry

# 页面配置
st.set_page_config(
    page_title="🌏 智能出行助手",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定义CSS样式
st.markdown("""
<style>
    /* 主容器样式 */
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 10px;
        margin-bottom: 2rem;
        color: white;
        text-align: center;
    }

    .main-header h1 {
        margin: 0;
        font-size: 2.5rem;
        font-weight: 700;
    }

    .main-header p {
        margin: 0.5rem 0 0 0;
        opacity: 0.9;
    }

    /* 结果卡片样式 */
    .result-card {
        background: white;
        padding: 1.5rem;
        border-radius: 10px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        margin-bottom: 1rem;
        border-left: 4px solid #667eea;
    }

    /* 步骤卡片样式 */
    .step-card {
        background: #f8f9fa;
        padding: 1rem;
        border-radius: 8px;
        margin-bottom: 0.5rem;
        border-left: 3px solid #28a745;
    }

    /* 思考过程样式 */
    .thought {
        color: #6c757d;
        font-style: italic;
        font-size: 0.9rem;
    }

    /* 动作样式 */
    .action {
        color: #007bff;
        font-weight: 600;
    }

    /* 观察结果样式 */
    .observation {
        color: #28a745;
    }

    /* 侧边栏样式 */
    .sidebar-info {
        background: #f8f9fa;
        padding: 1rem;
        border-radius: 8px;
        margin-bottom: 1rem;
    }

    /* 成功消息 */
    .success-box {
        background: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
    }

    /* 信息框 */
    .info-box {
        background: #d1ecf1;
        border: 1px solid #bee5eb;
        color: #0c5460;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
    }

    /* 警告框 */
    .warning-box {
        background: #fff3cd;
        border: 1px solid #ffeaa7;
        color: #856404;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
    }

    /* 标签样式 */
    .tag {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        background: #667eea;
        color: white;
        border-radius: 20px;
        font-size: 0.85rem;
        margin-right: 0.5rem;
        margin-bottom: 0.5rem;
    }

    /* 预算项样式 */
    .budget-item {
        display: flex;
        justify-content: space-between;
        padding: 0.5rem 0;
        border-bottom: 1px solid #e9ecef;
    }

    .budget-item:last-child {
        border-bottom: none;
        font-weight: 600;
        font-size: 1.1rem;
        color: #667eea;
    }
</style>
""", unsafe_allow_html=True)


def init_agent() -> CustomReActAgent:
    """初始化Agent"""
    if "agent" not in st.session_state:
        with st.spinner("正在初始化出行助手..."):
            memory = HybridRAGMemory()
            tools = ToolRegistry(memory=memory)
            st.session_state.agent = CustomReActAgent(tools=tools, memory=memory)
    return st.session_state.agent


def render_header():
    """渲染页面头部"""
    st.markdown("""
    <div class="main-header">
        <h1>🌏 智能出行助手</h1>
        <p>基于 ReAct + 混合 RAG 的旅行规划 AI 助手</p>
    </div>
    """, unsafe_allow_html=True)


def render_sidebar():
    """渲染侧边栏"""
    with st.sidebar:
        st.markdown("### 🎯 出行设置")

        # 目的地
        destination = st.text_input(
            "📍 目的地",
            placeholder="例如：京都、巴黎、马尔代夫...",
            help="输入你想去的城市或国家"
        )

        # 出行天数
        duration_days = st.slider(
            "📅 出行天数",
            min_value=1,
            max_value=30,
            value=5,
            help="计划出行多少天"
        )

        # 预算
        budget = st.number_input(
            "💰 预算（元）",
            min_value=1000,
            max_value=100000,
            value=8000,
            step=1000,
            help="总预算金额"
        )

        # 人数
        travelers = st.slider(
            "👥 出行人数",
            min_value=1,
            max_value=10,
            value=1,
            help="出行总人数"
        )

        # 出行日期
        travel_date = st.date_input(
            "📆 出行日期",
            help="计划出行的日期"
        )

        # 偏好标签
        st.markdown("#### 🏷️ 旅行偏好")
        preference_options = ["文化", "美食", "摄影", "购物", "自然", "冒险", "休闲", "历史"]
        preferences = st.multiselect(
            "选择你的偏好",
            preference_options,
            default=["文化", "美食"],
            help="可以选择多个偏好"
        )

        # 快速预设
        st.markdown("---")
        st.markdown("### ⚡ 快速预设")
        preset = st.selectbox(
            "选择预设方案",
            ["自定义", "浪漫蜜月", "亲子游", "独自旅行", "文化探索", "美食之旅", "摄影采风"],
            help="快速应用推荐的出行设置"
        )

        if preset != "自定义":
            apply_preset(preset)

        return {
            "destination": destination,
            "duration_days": duration_days,
            "budget": budget,
            "travelers": travelers,
            "travel_date": str(travel_date),
            "preferences": preferences
        }


def apply_preset(preset: str):
    """应用预设方案"""
    presets = {
        "浪漫蜜月": {
            "preferences": ["休闲", "美食", "摄影"],
            "duration_days": 7,
            "budget": 15000
        },
        "亲子游": {
            "preferences": ["文化", "自然", "休闲"],
            "duration_days": 5,
            "budget": 10000
        },
        "独自旅行": {
            "preferences": ["文化", "历史", "摄影"],
            "duration_days": 4,
            "budget": 5000
        },
        "文化探索": {
            "preferences": ["文化", "历史", "美食"],
            "duration_days": 6,
            "budget": 8000
        },
        "美食之旅": {
            "preferences": ["美食", "购物", "休闲"],
            "duration_days": 5,
            "budget": 10000
        },
        "摄影采风": {
            "preferences": ["摄影", "自然", "文化"],
            "duration_days": 7,
            "budget": 12000
        }
    }

    if preset in presets:
        settings = presets[preset]
        st.session_state.update(settings)


def render_main_area(params: dict):
    """渲染主区域"""
    # 问题输入
    st.markdown("### 💬 开始你的旅行规划")

    # 常见问题快捷按钮
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("🏯 推荐必游景点"):
            params["instruction"] = f"帮我规划{params['destination']}的必游景点路线"
    with col2:
        if st.button("🍜 美食推荐"):
            params["instruction"] = f"推荐{params['destination']}的特色美食"
    with col3:
        if st.button("💰 预算建议"):
            params["instruction"] = f"帮我计算{params['destination']}旅行的费用预算"

    # 自定义问题输入
    instruction = st.text_area(
        "或者输入你的具体需求...",
        placeholder=f"例如：帮我规划{params['destination']}{params['duration_days']}天的行程，包含景点、美食、住宿和交通建议",
        height=100,
        help="详细描述你的旅行需求"
    )

    if not instruction:
        st.info("👆 请输入你的旅行需求，或者点击上面的快捷按钮")
        return

    # 生成按钮
    submit_col1, submit_col2, submit_col3 = st.columns([1, 2, 1])
    with submit_col2:
        if st.button("🚀 开始规划", use_container_width=True, type="primary"):
            run_agent(params | {"instruction": instruction})


def run_agent(task_params: dict):
    """运行Agent"""
    # 显示加载状态
    with st.spinner("🤖 AI 助手正在为您规划行程，请稍候..."):
        try:
            # 创建任务
            task = TaskContext(**task_params)

            # 获取或初始化Agent
            agent = init_agent()

            # 运行Agent
            result = agent.run(task)

            # 显示结果
            render_result(result, task)

        except Exception as e:
            st.error(f"❌ 发生错误：{str(e)}")
            st.exception(e)


def render_result(result, task: TaskContext):
    """渲染结果"""
    st.markdown("---")

    # 成功提示
    st.markdown(f"""
    <div class="success-box">
        <strong>✅ 行程规划完成！</strong><br>
        目的地：{task.destination} | 天数：{task.duration_days}天 | 预算：{task.budget}元 | 人数：{task.travelers}人
    </div>
    """, unsafe_allow_html=True)

    # 意图标签
    if result.intent:
        st.markdown(f"""
        <div>
            <span class="tag">🎯 意图：{result.intent}</span>
            <span class="tag">📊 执行步数：{len(result.steps)}</span>
            <span class="tag">📚 知识库命中：{len(result.memory_hits)}</span>
        </div>
        """, unsafe_allow_html=True)

    # 执行计划
    if result.plan:
        with st.expander("📋 执行计划", expanded=False):
            for i, step in enumerate(result.plan, 1):
                st.markdown(f"{i}. {step}")

    # 主要结果
    st.markdown("## 🌟 旅行建议")

    if result.final_answer:
        st.markdown(f"""
        <div class="result-card">
            {result.final_answer.replace(chr(10), '<br>')}
        </div>
        """, unsafe_allow_html=True)

    # 详细执行步骤
    if result.steps:
        st.markdown("---")
        st.markdown("## 🔍 详细执行过程")

        # 使用tab来组织不同类型的步骤
        tab1, tab2, tab3 = st.tabs(["📝 执行步骤", "🧠 思考过程", "📊 工具调用"])

        with tab1:
            for i, step in enumerate(result.steps, 1):
                with st.expander(f"步骤 {i}: {step.action}", expanded=False):
                    st.markdown(f"""
                    <div class="step-card">
                        <div><strong>思考：</strong> <span class="thought">{step.thought}</span></div>
                        <div><strong>动作：</strong> <span class="action">{step.action}</span></div>
                        <div><strong>反思：</strong> {step.reflection}</div>
                    </div>
                    """, unsafe_allow_html=True)

                    # 显示观察结果
                    if step.observation:
                        with st.json(step.observation):
                            pass

        with tab2:
            for i, step in enumerate(result.steps, 1):
                st.markdown(f"""
                <div class="step-card">
                    <strong>步骤 {i}</strong><br>
                    <span class="thought">{step.thought}</span>
                </div>
                """, unsafe_allow_html=True)

        with tab3:
            # 统计工具调用
            tool_calls = {}
            for step in result.steps:
                action = step.action
                tool_calls[action] = tool_calls.get(action, 0) + 1

            # 显示统计
            st.markdown("### 📈 工具调用统计")
            for tool, count in tool_calls.items():
                st.metric(tool, count)

            st.markdown("### 📝 调用详情")
            for i, step in enumerate(result.steps, 1):
                st.markdown(f"""
                <div class="step-card">
                    <strong>{i}. {step.action}</strong><br>
                    <small>参数：{json.dumps(step.action_input, ensure_ascii=False)}</small>
                </div>
                """, unsafe_allow_html=True)

    # 知识库检索结果
    if result.memory_hits:
        st.markdown("---")
        st.markdown("## 📚 知识库检索结果")

        for i, hit in enumerate(result.memory_hits[:5], 1):
            st.markdown(f"""
            <div class="info-box">
                <strong>{i}. [{hit.source}] - 相关度：{hit.score:.1f}</strong><br>
                {hit.content[:200]}...
            </div>
            """, unsafe_allow_html=True)


def render_footer():
    """渲染页脚"""
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #6c757d; padding: 2rem;">
        <p>💡 <strong>提示：</strong>你可以随时调整侧边栏的参数，重新生成行程建议</p>
        <p style="font-size: 0.9rem;">🌏 智能出行助手 | 基于 ReAct + 混合 RAG 技术</p>
    </div>
    """, unsafe_allow_html=True)


def main():
    """主函数"""
    # 渲染头部
    render_header()

    # 渲染侧边栏并获取参数
    params = render_sidebar()

    # 渲染主区域
    render_main_area(params)

    # 渲染页脚
    render_footer()


if __name__ == "__main__":
    main()
