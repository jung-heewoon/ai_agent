# app/rag/chain.py
from operator import itemgetter

from langchain_core.documents import Document
from langchain_core.runnables import RunnableLambda, RunnablePassthrough

from app.config import FETCH_K, QUERY_REWRITE, RERANKER, SEARCH_MODE, SYSTEM_PROMPT, TOP_K
from app.llm import generate_answer
from app.prompts import load_prompt
from app.rag.hybrid import build_hybrid_retriever, get_keyword_search, rrf
from app.rag.rerank import arerank
from app.rag.rewrite import condense_question, multi_queries, rewrite_query
from app.rag.store import get_vectorstore


def format_docs(docs: list[Document]) -> str:
    """검색된 조항들을 프롬프트에 넣을 글 하나로 만든다."""
    return "\n\n".join(d.page_content for d in docs)


def build_messages(inputs: dict) -> list[dict[str, str]]:
    """grounded.md에 검색된 조항을 채워 메시지를 조립한다. 질문은 다시 쓴 질문(standalone)을 쓴다."""
    system = load_prompt("grounded", system=SYSTEM_PROMPT, regulations=format_docs(inputs["docs"]))
    question = inputs.get("standalone") or inputs["question"]
    return [{"role": "system", "content": system}, {"role": "user", "content": question}]


def build_retriever(k: int = TOP_K, search: str = SEARCH_MODE, rewrite: str = QUERY_REWRITE, reranker: str = RERANKER):
    """질문(str) → 조항 k개. 설정에 따라 질문 다시 쓰기 · 하이브리드 검색 · 리랭커를 켜고 끈다."""
    store = get_vectorstore()
    pool = FETCH_K if reranker != "none" else k  # 리랭커를 쓰면 후보를 널널히 가져온다
    if search == "hybrid":
        base = build_hybrid_retriever(store, k=pool)  # 4장
    elif search == "keyword":
        base = RunnableLambda(lambda q: get_keyword_search().search(q, k=pool), name="keyword_search")  # 4장
    else:
        base = store.as_retriever(search_kwargs={"k": pool})  # STEP 03

    async def retrieve(question: str) -> list[Document]:
        if rewrite == "rewrite":  # 5장: 원래 질문 + 규정 용어로 바꾼 질문
            queries = [question, await rewrite_query(question)]
        elif rewrite == "multi":  # 5장: 원래 질문 + 다른 관점의 질문 3개
            queries = await multi_queries(question)
        else:
            queries = [question]
        rankings = await base.abatch(queries)  # 질문이 여러 개면 한꺼번에 검색한다
        docs = rrf(rankings) if len(rankings) > 1 else rankings[0]
        if reranker != "none":  # 6장: 후보를 다시 줄 세운다
            docs = await arerank(question, docs[:pool], top_n=k, name=reranker)
        return docs[:k]

    return RunnableLambda(retrieve, name="retrieve")


async def make_standalone(inputs: dict) -> str:
    """앞 대화(history)가 있으면 혼자 읽어도 뜻이 통하는 질문으로 바꾼다. 없으면 그대로."""
    return await condense_question(inputs.get("history") or [], inputs["question"])


def build_rag_chain(k: int = TOP_K):
    """{"question", "history"} → 독립 질문 → 조항 검색 → 메시지 조립 → 구조화 답변.

    결과 딕셔너리에 question, standalone(검색에 쓴 질문), docs, messages, answer가 모두 남는다.
    """
    retriever = build_retriever(k)
    return (
        RunnablePassthrough.assign(standalone=RunnableLambda(make_standalone))
        | RunnablePassthrough.assign(docs=itemgetter("standalone") | retriever)
        | RunnablePassthrough.assign(messages=RunnableLambda(build_messages))
        | RunnablePassthrough.assign(answer=itemgetter("messages") | RunnableLambda(generate_answer))
    )
