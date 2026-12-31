# app/rag/docx_loader.py
"""
app/rag/docx_loader.py — 워드(DOCX) 문서 로더

python-docx 라이브러리로 DOCX를 읽는다.
HWP 로더와 같은 방식으로 BaseLoader를 상속하고, lazy_load()에서 Document를 하나씩 내보낸다.

DOCX 파일의 생김새
  ┌─ ZIP 압축 파일 (파일 안에 XML 파일들이 들어 있는 구조)
  │   ├─ [Content_Types].xml
  │   ├─ word/
  │   │    ├─ document.xml : 본문
  │   │    ├─ header1.xml  : 머리글
  │   │    └─ footer1.xml  : 바닥글
  │   └─ …
  └─ python-docx가 이 구조를 대신 읽어 준다.
       word.paragraphs : 본문 문단
       word.tables     : 표

※ .doc(예전 워드 형식)는 이 로더로 읽지 못한다.
   워드에서 '다른 이름으로 저장 → Word 문서(*.docx)'로 바꿔서 쓰자.

준비: uv add python-docx
"""

from collections.abc import Iterator
from pathlib import Path

from docx import Document as WordDocument
from docx.document import Document as WordDocumentType
from docx.opc.exceptions import PackageNotFoundError
from docx.oxml.ns import qn
from docx.table import Table, _Cell
from docx.text.paragraph import Paragraph
from langchain_core.document_loaders import BaseLoader
from langchain_core.documents import Document


class DocxLoader(BaseLoader):
    """DOCX 파일을 읽어 문단마다 Document 하나를 만든다."""

    def __init__(self, file_path: str | Path):
        self.file_path = Path(file_path)

    # ── 이것만 만들면 load()도 자동으로 생긴다 ──────────────────────
    def lazy_load(self) -> Iterator[Document]:
        try:
            word = WordDocument(str(self.file_path))
        except (PackageNotFoundError, KeyError) as e:
            raise ValueError(
                f"워드 파일을 읽을 수 없다: {self.file_path.name} "
                "(암호가 걸렸거나 .docx 형식이 아닐 수 있다)"
            ) from e

        for index, paragraph in enumerate(self._iter_paragraphs(word)):
            text = paragraph.text.strip()
            if not text:
                continue
            yield Document(
                page_content=text,
                metadata={"source": self.file_path.as_posix(), "paragraph": index},
            )

    # ── 아래는 python-docx의 문서 구조를 도는 도우미 ────────────────
    @classmethod
    def _iter_paragraphs(cls, block: WordDocumentType | _Cell) -> Iterator[Paragraph]:
        """본문과 표 안의 문단을 문서 순서대로 내보낸다."""
        element = block.element.body if isinstance(block, WordDocumentType) else block._tc
        for child in element.iterchildren():
            if child.tag == qn("w:p"):
                yield Paragraph(child, block)
            elif child.tag == qn("w:tbl"):
                table = Table(child, block)
                seen = set()
                for row in table.rows:
                    for cell in row.cells:
                        if cell._tc in seen:   # 병합된 칸은 한 번만 읽는다
                            continue
                        seen.add(cell._tc)
                        yield from cls._iter_paragraphs(cell)
