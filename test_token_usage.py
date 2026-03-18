"""测试实际token消耗"""
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from dotenv import load_dotenv
from src.graph import create_graph
from src.state import AgentState
from langchain_community.callbacks import get_openai_callback

load_dotenv()

def test_token_usage():
    print("测试token消耗...")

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
        with get_openai_callback() as cb:
            for event in graph.stream(initial_state):
                for node_name, node_output in event.items():
                    print(f"完成: {node_name}")

            print("\n=== Token 使用统计 ===")
            print(f"总 Tokens: {cb.total_tokens}")
            print(f"输入 Tokens: {cb.prompt_tokens}")
            print(f"输出 Tokens: {cb.completion_tokens}")
            print(f"总成本: ${cb.total_cost:.4f}")
            print(f"\n每个节点平均: {cb.total_tokens / 4:.0f} tokens")

            return cb.total_tokens
    except Exception as e:
        print(f"测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    test_token_usage()
