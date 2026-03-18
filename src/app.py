
            # 流式执行
            status_container = st.container()
            progress_bar = st.progress(0)
            
            with status_container:
                st.subheader("🤖 Agent 工作状态")
                
                step = 0
                for event in graph.stream(initial_state):
                    step += 1
                    progress_bar.progress(min(step * 20, 100))
                    
                    for node_name, node_output in event.items():
                        with st.expander(f"✅ {node_name}", expanded=True):
                            if "feedback" in node_output and node_output["feedback"]:
                                st.markdown(node_output["feedback"])
                            elif "market_data" in node_output:
                                st.info("市场调研完成")
                            elif "tech_data" in node_output:
                                st.info("技术分析完成")
                
                final_state = node_output
                st.session_state.report = final_state.get("feedback", "")
            
            progress_bar.progress(100)
            st.success("✨ 分析完成！")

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
