"""测试token优化后的系统"""
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from dotenv import load_dotenv
from src.graph import create_graph
from src.state import AgentState

load_dotenv()

def test_simple_idea():
    print("测试token优化...")

    graph = create_graph()

    initial_state: AgentState = {
        "startup_idea": "AI健身教练",
        "market_data": {},
        "tech_data": {},
        "feedback": "",
        "next_node": "",
        "round_count": 0
    }

    try:
        for event in graph.stream(initial_state):
            for node_name, node_output in event.items():
                print(f"完成: {node_name}")

        print("\n测试成功！")
        print(f"轮次: {node_output.get('round_count', 0)}")
        print(f"\n报告预览:\n{node_output.get('feedback', '')[:200]}...")
        return True
    except Exception as e:
        print(f"测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_simple_idea()
