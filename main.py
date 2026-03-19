"""命令行入口"""
from dotenv import load_dotenv
from src.graph import create_graph
from src.state import AgentState

load_dotenv()


def main():
    print("🚀 Nexus Engine - AI 市场验证系统")
    print("=" * 50)

    idea = input("\n💡 请输入你的创业想法：")

    if not idea.strip():
        print("❌ 创业想法不能为空")
        return

    print("\n🔍 正在启动多智能体分析...\n")

    graph = create_graph()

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

    for event in graph.stream(initial_state):
        for node_name, node_output in event.items():
            print(f"✅ {node_name} 完成")

    print("\n" + "=" * 50)
    print("📊 最终报告：\n")
    print(node_output.get("feedback", "未生成报告"))


if __name__ == "__main__":
    main()
