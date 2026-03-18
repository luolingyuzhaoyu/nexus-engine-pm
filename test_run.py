"""测试脚本 - 运行完整流程并记录日志"""
import sys
import io
from dotenv import load_dotenv
from src.graph import create_graph
from src.state import AgentState

# 设置UTF-8编码
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

load_dotenv()

def test_run():
    print("=" * 60)
    print("Nexus Engine - 测试运行")
    print("=" * 60)

    # 测试创业想法
    idea = "AI驱动的个性化健身教练应用"
    print(f"\n创业想法: {idea}\n")

    # 创建图
    print("初始化 LangGraph...")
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

    # 不需要配置（已禁用checkpointer）

    print("开始执行多智能体分析...\n")
    print("-" * 60)

    try:
        step = 0
        for event in graph.stream(initial_state):
            step += 1
            for node_name, node_output in event.items():
                print(f"\n[步骤 {step}] {node_name} 执行完成")

                # 显示部分输出
                if "market_data" in node_output and node_output["market_data"]:
                    print("  市场数据已收集")
                if "tech_data" in node_output and node_output["tech_data"]:
                    print("  技术数据已分析")
                if "feedback" in node_output and node_output["feedback"]:
                    feedback_preview = node_output['feedback'][:100].replace('\n', ' ')
                    print(f"  反馈: {feedback_preview}...")

        print("\n" + "-" * 60)
        print("\n分析完成！\n")
        print("=" * 60)
        print("最终报告:")
        print("=" * 60)
        print(node_output.get("feedback", "未生成报告"))
        print("=" * 60)

    except Exception as e:
        print(f"\n执行出错: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_run()
