# app/rag/hybrid.py
import re
from functools import lru_cache

from kiwipiepy import Kiwi
from langchain_core.documents import Document
from langchain_core.runnables import RunnableLambda
from rank_bm25 import BM25Okapi

from app.config import RULES_PATH
from app.rag.loader import load_document
from app.rag.splitter import split_by_article

# 뜻이 있는 말만 남긴다: 명사, 대명사, 동사, 형용사, 어근, 영어, 숫자, 한자 (조사·어미는 버린다)
KEEP_TAGS = ("NN", "NP", "VV", "VA", "XR", "SL", "SN", "SH")
# "제53조"처럼 조항 번호를 직접 가리키는 말. Kiwi는 "제/53/조"로 쪼개고 "제"를 버려서
# 뒤의 "53"·"조"만 남는다 → 다른 조항이 참조한 "제53조"나 흔한 "조"까지 걸려 순위가 뒤집힌다.
ARTICLE_PATTERN = re.compile(r"제\s*(\d+)\s*조")


def title_words(chunks: list[Document]) -> set[str]:
    """조항 제목에서 두 글자 이상 낱말을 뽑는다. 예: '경조금', '비밀번호', '유급휴가'"""
    words = set()
    for c in chunks:
        words.update(w for w in re.split(r"[\s·과와의]+", c.metadata["title"]) if len(w) >= 2)
    return words


class KeywordSearch:
    """Kiwi로 낱말을 자르고 BM25로 점수를 매기는 키워드 검색"""

    def __init__(self, chunks: list[Document]):
        self.chunks = chunks
        self.kiwi = Kiwi()
        for word in title_words(chunks):  # 규정 용어를 한 낱말로 알아보게 사전에 넣는다
            self.kiwi.add_user_word(word, "NNG")
        self.bm25 = BM25Okapi([self.tokenize(c.page_content) for c in chunks])

    def tokenize(self, text: str) -> list[str]:
        articles = [f"제{num}조" for num in ARTICLE_PATTERN.findall(text)]  # 조항 번호는 한 낱말로 본다
        rest = ARTICLE_PATTERN.sub(" ", text)  # '제'·'53'·'조'가 따로 남지 않게 지운다
        words = [t.form for t in self.kiwi.tokenize(rest) if t.tag.startswith(KEEP_TAGS)]
        return articles + words

    def search(self, question: str, k: int) -> list[Document]:
        scores = self.bm25.get_scores(self.tokenize(question))
        named = {f"제{num}조" for num in ARTICLE_PATTERN.findall(question)}  # 질문이 직접 댄 조항 번호
        # 직접 댄 조항을 먼저, 그 안에서는 BM25 점수 순으로 정렬한다
        order = sorted(range(len(scores)),
                       key=lambda i: (self.chunks[i].metadata["article"] in named, scores[i]), reverse=True)[:k]
        return [self.chunks[i] for i in order
                if scores[i] > 0 or self.chunks[i].metadata["article"] in named]  # 겹치는 낱말이 하나도 없으면 버린다


@lru_cache
def get_keyword_search(path: str = RULES_PATH) -> KeywordSearch:
    """키워드 검색기는 한 번만 만든다 (메모리에 들고 있는다)."""
    return KeywordSearch(split_by_article(load_document(path)))


def rrf(rankings: list[list[Document]], c: int = 60, weights: list[float] | None = None) -> list[Document]:
    """여러 검색 결과를 순위로 합친다. 점수 = Σ 가중치 / (c + 순위)"""
    weights = weights or [1.0] * len(rankings)
    scores: dict[str, float] = {}
    docs: dict[str, Document] = {}
    for ranking, w in zip(rankings, weights):
        for rank, doc in enumerate(ranking, start=1):
            key = doc.metadata["article"]
            scores[key] = scores.get(key, 0.0) + w / (c + rank)
            docs[key] = doc
    order = sorted(scores, key=scores.get, reverse=True)
    return [docs[key] for key in order]


def build_hybrid_retriever(store, k: int, fetch_k: int = 10, keyword_weight: float = 1.0):
    keyword = get_keyword_search()

    def hybrid_search(question: str) -> list[Document]:
        vector_docs = store.similarity_search(question, k=fetch_k)
        keyword_docs = keyword.search(question, k=fetch_k)
        return rrf([vector_docs, keyword_docs], weights=[1.0, keyword_weight])[:k]

    return RunnableLambda(hybrid_search, name="hybrid_search")