"""测试外部API和token监控"""
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from dotenv import load_dotenv
from src.graph import create_graph
from src.state import AgentState

load_dotenv()

def test_with_api():
    print("测试外部API + Token监控...\n")

    graph = create_graph()
    initial_state: AgentState = {
        "startup_idea": "AI驱动的代码审查工具",
        "market_data": {},
        "tech_data": {},
        "feedback": "",
        "next_node": "",
        "round_count": 0,
        "token_count": 0
    }

    try:
        for event in graph.stream(initial_state):
            for node_name, node_output in event.items():
                tokens = node_output.get("token_count", 0)
                print(f"完成: {node_name} | 累积Token: {tokens}")

        final_state = node_output
        print(f"\n=== 最终统计 ===")
        print(f"总Token: {final_state.get('token_count', 0)}")
        print(f"轮次: {final_state.get('round_count', 0)}")
        print(f"占128K: {final_state.get('token_count', 0)/128000*100:.1f}%")
        print(f"\n报告预览:\n{final_state.get('feedback', '')[:300]}...")

        return True
    except Exception as e:
        print(f"测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_with_api()
