"""手动估算token消耗"""
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from dotenv import load_dotenv
from src.graph import create_graph
from src.state import AgentState

load_dotenv()

def estimate_tokens(text):
    """简单估算：中文1.5 tokens/字，英文0.25 tokens/字符"""
    chinese = sum(1 for c in text if '\u4e00' <= c <= '\u9fff')
    other = len(text) - chinese
    return int(chinese * 1.5 + other * 0.25)

def test_with_estimation():
    print("测试并估算token消耗...\n")

    graph = create_graph()
    initial_state: AgentState = {
        "startup_idea": "AI健身教练",
        "market_data": {},
        "tech_data": {},
        "feedback": "",
        "next_node": "",
        "round_count": 0
    }

    total_tokens = 0
    node_tokens = {}

    try:
        for event in graph.stream(initial_state):
            for node_name, node_output in event.items():
                # 估算该节点的token
                market_text = str(node_output.get("market_data", {}))
                tech_text = str(node_output.get("tech_data", {}))
                feedback_text = node_output.get("feedback", "")

                node_token = estimate_tokens(market_text + tech_text + feedback_text)
                node_tokens[node_name] = node_token
                total_tokens += node_token

                print(f"完成: {node_name} (估算 ~{node_token} tokens)")

        print("\n=== Token 估算统计 ===")
        for node, tokens in node_tokens.items():
            print(f"{node}: ~{tokens} tokens")
        print(f"\n总计: ~{total_tokens} tokens")
        print(f"占128K限制的: {total_tokens/128000*100:.1f}%")

    except Exception as e:
        print(f"测试失败: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_with_estimation()
