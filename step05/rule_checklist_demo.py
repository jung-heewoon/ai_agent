# step05/rule_checklist_demo.py — 도전: LLM을 부르는 도구 확인 (LLM·임베딩 호출 비용이 든다)
import asyncio

from app.agent.tools import rule_checklist

print(asyncio.run(rule_checklist.ainvoke({"topic": "출장 다녀와서 할 일"})))
