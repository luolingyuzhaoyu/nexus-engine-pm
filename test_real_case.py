"""测试具体创业想法"""
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from dotenv import load_dotenv
from src.graph import create_graph
from src.state import AgentState

load_dotenv()

def test_real_idea():
    print("测试创业想法：应届生简历自动填写工具\n")

    graph = create_graph()
    initial_state: AgentState = {
        "messages": [],
        "startup_idea": "帮助应届生校招时自动填写各公司的招聘网站上的简历信息",
        "market_data": {},
        "tech_data": {},
        "feedback": "",
        "next_node": "",
        "round_count": 0,
        "token_count": 0,
        "memory_compressed": False
    }

    try:
        for event in graph.stream(initial_state):
            for node_name, node_output in event.items():
                tokens = node_output.get("token_count", 0)
                compressed = node_output.get("memory_compressed", False)
                msg_count = len(node_output.get("messages", []))

                print(f"完成: {node_name}")
                print(f"  Token: {tokens} | Messages: {msg_count} | 压缩: {compressed}")

        final_state = node_output
        print(f"\n{'='*60}")
        print(f"总Token: {final_state.get('token_count', 0)}")
        print(f"轮次: {final_state.get('round_count', 0)}")
        print(f"Messages数: {len(final_state.get('messages', []))}")
        print(f"记忆压缩: {final_state.get('memory_compressed', False)}")
        print(f"占128K: {final_state.get('token_count', 0)/128000*100:.1f}%")
        print(f"{'='*60}")

        print(f"\n最终报告:\n")
        print(final_state.get('feedback', ''))

        return final_state.get('token_count', 0)
    except Exception as e:
        print(f"测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    test_real_idea()
