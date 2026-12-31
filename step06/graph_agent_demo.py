# step06/graph_agent_demo.py — 1장: 우리가 그린 에이전트 그래프를 한 칸씩 따라가 본다 (LLM 호출 비용이 든다)
import asyncio

from langchain_core.messages import HumanMessage

from app.agent.tools import add_business_days, make_hr_tools, search_rules, today
from app.graph.agent_graph import build_agent_graph
from app.llm import chat_model
from app.prompts import load_prompt

TOOLS = [search_rules, add_business_days, today, *make_hr_tools("E001")[:1]]  # 1장에서는 조회 도구만 (신청 도구는 4장)
graph = build_agent_graph(chat_model, TOOLS, load_prompt("agent", company="에이랩 주식회사"))


async def main() -> None:
    question = "오늘 출장에서 돌아왔으면 출장 보고서는 언제까지 내야 해?"
    print(f"Q. {question}")
    # stream_mode="values": 한 번 받을 때마다 지금까지의 상태 전체를 받는다
    async for chunk in graph.astream({"messages": [HumanMessage(question)]}, stream_mode="values"):
        print(f"메시지 {len(chunk['messages'])}개 — 마지막: {type(chunk['messages'][-1]).__name__}")


asyncio.run(main())