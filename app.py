"""Streamlit 交互界面"""
import streamlit as st
from datetime import datetime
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
if "idea" not in st.session_state:
    st.session_state.idea = ""
if "iterate_msg" not in st.session_state:
    st.session_state.iterate_msg = None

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
                "round_count": 0,
                "token_count": 0,
                "memory_compressed": False
            }

            # 流式执行
            try:
                progress_bar = st.progress(0)
                status_text = st.empty()
                results_container = st.container()

                node_map = {
                    "market_researcher": "🔍 市场研究员",
                    "tech_expert": "💻 技术专家",
                    "supervisor": "🎯 战略监督者",
                    "report_generator": "📝 报告生成器"
                }

                step = 0

                with results_container:
                    for event in graph.stream(initial_state):
                        for node_name, node_output in event.items():
                            step += 1
                            progress_bar.progress(min(step / 4, 0.95) if node_name != "report_generator" else 1.0)
                            status_text.text(f"正在执行: {node_map.get(node_name, node_name)}")

                            with st.expander(f"✅ {node_map.get(node_name, node_name)} - 完成"):
                                if node_name == "market_researcher":
                                    st.markdown(node_output.get("market_data", {}).get("analysis", ""))
                                elif node_name == "tech_expert":
                                    st.markdown(node_output.get("tech_data", {}).get("analysis", ""))
                                elif node_name == "supervisor":
                                    st.markdown(node_output.get("feedback", ""))

                    final_state = node_output
                    st.session_state.report = final_state.get("feedback", "")

                progress_bar.progress(1.0)
                status_text.text("✨ 分析完成！")
                st.success(f"Token使用: {final_state.get('token_count', 0)} | 轮次: {final_state.get('round_count', 0)}")
                st.session_state.idea = idea
            except Exception as e:
                st.error(f"执行出错: {str(e)}")

# 显示报告
if st.session_state.report:
    # 显示迭代成功提示
    if st.session_state.iterate_msg:
        st.success(st.session_state.iterate_msg)
        st.session_state.iterate_msg = None

    st.divider()
    st.subheader("📊 市场验证报告")
    st.markdown(st.session_state.report)

    # 导出功能 (#10)
    st.divider()
    col1, col2 = st.columns(2)
    with col1:
        # Markdown 下载
        report_md = f"# PRD - {st.session_state.idea}\n\n生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n---\n\n{st.session_state.report}"
        st.download_button(
            label="📥 下载 Markdown",
            data=report_md,
            file_name=f"PRD_{datetime.now().strftime('%Y%m%d_%H%M')}.md",
            mime="text/markdown"
        )
    with col2:
        # 纯文本下载
        st.download_button(
            label="📄 下载 TXT",
            data=st.session_state.report,
            file_name=f"PRD_{datetime.now().strftime('%Y%m%d_%H%M')}.txt",
            mime="text/plain"
        )

    # 反馈迭代
    st.divider()
    feedback = st.text_area("💬 对报告有修改意见？", placeholder="例如：请深入分析竞品的定价策略")

    if st.button("🔄 重新迭代"):
        if not feedback:
            st.warning("请输入修改意见")
        else:
            with st.spinner("正在根据反馈重新分析..."):
                graph = create_graph()

                # 将用户反馈注入创业想法，触发新一轮分析
                enriched_idea = f"{st.session_state.idea}\n\n【用户反馈】{feedback}\n\n【上一轮报告摘要】{st.session_state.report[:500]}"

                iterate_state: AgentState = {
                    "messages": [],
                    "startup_idea": enriched_idea,
                    "market_data": {},
                    "tech_data": {},
                    "feedback": "",
                    "next_node": "",
                    "round_count": 0,
                    "token_count": 0,
                    "memory_compressed": False
                }

                try:
                    for event in graph.stream(iterate_state):
                        for node_name, node_output in event.items():
                            pass
                    final = node_output
                    st.session_state.report = final.get("feedback", "")
                    st.session_state.iterate_msg = f"✅ 迭代完成！已根据你的反馈重新生成报告（Token使用: {final.get('token_count', 0)}）"
                    st.rerun()
                except Exception as e:
                    st.error(f"迭代出错: {str(e)}")
