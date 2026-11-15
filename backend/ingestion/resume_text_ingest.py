"""Reads the words out of a résumé file so the letter writer can use them as evidence."""
from pathlib import Path


def resume_text(path: str) -> str:
    """The file's text, or '' when the type is not one we can read or the file holds no text."""
    kind = Path(path).suffix.lower()
    try:
        if kind == ".docx":
            return _docx_text(path)
        if kind == ".pdf":
            return _pdf_text(path)
        if kind in (".txt", ".md", ".rtf"):
            return Path(path).read_text(encoding="utf8", errors="replace").strip()
    except Exception:  # a damaged file is treated like an unreadable one, and reported as such
        return ""
    return ""


def _docx_text(path: str) -> str:
    from docx import Document
    from docx.table import Table

    document = Document(path)
    lines = []
    for block in document.iter_inner_content():  # keep paragraphs and tables in document order
        if not isinstance(block, Table):
            lines.append(_marked(block))
            continue
        for row in block.rows:
            cells = []
            for cell in row.cells:
                if cell.text.strip() and cell.text.strip() not in cells:
                    cells.append(cell.text.strip())
            lines.append(" | ".join(cells))
    return "\n".join(line for line in lines if line.strip())


def _marked(paragraph) -> str:
    """Word keeps "this is a heading" and "this is a list item" in the style, not in the text.
    Mark them the way a plain-text résumé would, so the reader can tell them from ordinary lines."""
    text = paragraph.text
    if not text.strip():
        return text
    style = (paragraph.style.name or "").lower() if paragraph.style is not None else ""
    properties = paragraph._p.pPr
    if style.startswith("heading"):
        return "# " + text
    if "list" in style or (properties is not None and properties.numPr is not None):
        return "• " + text
    return text


def _pdf_text(path: str) -> str:
    from pypdf import PdfReader

    return "\n".join((page.extract_text() or "") for page in PdfReader(path).pages).strip()
