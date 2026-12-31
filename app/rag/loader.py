# app/rag/loader.py
from pathlib import Path

from langchain_core.documents import Document
from pypdf import PdfReader

from app.rag.docx_loader import DocxLoader
from app.rag.hwp_loader import HWPLoader


def load_txt(path: Path) -> list[Document]:
    """텍스트 파일 → Document 1개"""
    text = path.read_text(encoding="utf-8")
    return [Document(page_content=text, metadata={"source": path.as_posix()})]


def load_pdf(path: Path) -> list[Document]:
    """PDF → 페이지마다 Document 1개 (page는 0부터 센다)"""
    reader = PdfReader(path)
    return [
        Document(page_content=page.extract_text(), metadata={"source": path.as_posix(), "page": i})
        for i, page in enumerate(reader.pages)
    ]


def load_document(path: str | Path) -> list[Document]:
    """파일 확장자에 맞는 방법으로 문서를 읽는다. (txt·pdf·hwp·docx)"""
    path = Path(path)
    suffix = path.suffix.lower()
    if suffix in (".txt", ".md"):
        return load_txt(path)
    if suffix == ".pdf":
        return load_pdf(path)
    if suffix == ".hwp":
        return HWPLoader(path).load()
    if suffix in (".docx", ".docm"):
        return DocxLoader(path).load()
    if suffix == ".doc":
        raise ValueError("예전 워드 형식(.doc)은 읽을 수 없다. 워드에서 .docx로 저장해 주세요.")
    raise ValueError(f"읽을 수 없는 형식이다: {suffix}")