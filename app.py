"""Streamlit 交互界面"""
import streamlit as st
from src.graph import create_graph
from src.state import AgentState

st.set_page_config(page_title="Nexus Engine PM", page_icon="🚀", layout="wide")

st.title("🚀 Nexus Engine - AI 市场验证系统")
st.markdown("基于多智能体的创业想法验证平台")

# 初始化会话状态
if "messages" not in st.session_state:
    st.session_state.messages = []
if "report" not in st.session_state:
    st.session_state.report = None

# 用户输入
idea = st.text_input("💡 输入你的创业想法：", placeholder="例如：AI驱动的个性化健身教练应用")

if st.button("🔍 开始验证", type="primary"):
    if not idea:
        st.warning("请先输入创业想法")
    else:
        with st.spinner("正在启动多智能体分析..."):
            graph = create_graph()

            # 初始化状态
            initial_state: AgentState = {
                "messages": [],
                "startup_idea": idea,
                "market_data": {},
                "tech_data": {},
                "feedback": "",
                "next_node": "",
                "token_count": 0,
                "round_count": 0
            }

            # 流式执行
            try:
                status_container = st.container()

                with status_container:
                    st.subheader("🤖 Agent 工作状态")

                    for event in graph.stream(initial_state):
                        for node_name, node_output in event.items():
                            st.info(f"✅ {node_name} 完成")
                    
                    final_state = node_output
                    st.session_state.report = final_state.get("feedback", "")
                
                st.success("✨ 分析完成！")
            except Exception as e:
                st.error(f"执行出错: {str(e)}")

# 显示报告
if st.session_state.report:
    st.divider()
    st.subheader("📊 市场验证报告")
    st.markdown(st.session_state.report)
    
    # 反馈迭代
    st.divider()
    feedback = st.text_area("💬 对报告有修改意见？", placeholder="例如：请深入分析竞品的定价策略")
    
    if st.button("🔄 重新迭代"):
        if feedback:
            st.info("功能开发中：将根据反馈重新调研")
        else:
            st.warning("请输入修改意见")
