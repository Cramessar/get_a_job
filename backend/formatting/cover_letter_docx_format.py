"""Lays a finished letter out as a Word file, following the skill's "document_format" section."""
import io
import re

from docx import Document
from docx.shared import Inches, Pt, RGBColor

FALLBACK = {"body": {"font_family": "Calibri", "font_size_pt": 11, "line_spacing_multiple": 1.08, "space_after_pt": 9},
            "name": {"font_size_pt": 20, "bold": True, "space_after_pt": 3},
            "contact": {"font_size_pt": 10, "separator": " | ", "space_after_pt": 13, "fields": ["location", "phone", "email"]},
            "margins_inches": {"top": 0.65, "bottom": 0.65, "left": 0.85, "right": 0.85},
            "paper": {"width_inches": 8.5, "height_inches": 11}}


def letter_docx(letter: dict, document_format: dict | None) -> bytes:
    style = {key: {**value, **(document_format or {}).get(key, {})} for key, value in FALLBACK.items()}
    extra = {key: (document_format or {}).get(key, {}) for key in ("date", "salutation", "closing")}
    document = Document()
    section = document.sections[0]
    section.page_width, section.page_height = Inches(style["paper"]["width_inches"]), Inches(style["paper"]["height_inches"])
    for side, size in style["margins_inches"].items():
        setattr(section, f"{side}_margin", Inches(size))
    base = document.styles["Normal"]
    base.font.name, base.font.size = style["body"]["font_family"], Pt(style["body"]["font_size_pt"])
    base.font.color.rgb = RGBColor(0, 0, 0)
    base.paragraph_format.line_spacing = style["body"]["line_spacing_multiple"]
    base.paragraph_format.widow_control = True
    body_gap = style["body"]["space_after_pt"]

    def line(text, gap, size=None, bold=False, keep=False):
        paragraph = document.add_paragraph()
        run = paragraph.add_run(text)
        run.bold = bold
        if size:
            run.font.size = Pt(size)
        paragraph.paragraph_format.space_after = Pt(gap)
        paragraph.paragraph_format.keep_with_next = keep
        return paragraph

    candidate = letter["candidate"]
    line(candidate["name"], style["name"]["space_after_pt"], style["name"]["font_size_pt"], style["name"].get("bold", True), keep=True)
    contact = [candidate.get(field) for field in style["contact"]["fields"] if candidate.get(field)]
    if contact:
        line(style["contact"]["separator"].join(contact), style["contact"]["space_after_pt"], style["contact"]["font_size_pt"])
    line(letter["date"], extra["date"].get("space_after_pt", body_gap))
    line(letter["salutation"], extra["salutation"].get("space_after_pt", body_gap))
    for paragraph in letter["paragraphs"]:
        line(paragraph, body_gap)
    line(letter["closing"], extra["closing"].get("space_after_pt", 2), keep=True)
    line(letter["signature"], 0)
    document.core_properties.title = "Cover letter"
    document.core_properties.author = candidate["name"]
    out = io.BytesIO()
    document.save(out)
    return out.getvalue()


def letter_filename(letter: dict) -> str:
    company = (letter.get("application") or {}).get("company") or ""
    name = f"{letter['candidate']['name']} Cover Letter{' - ' + company if company else ''}"
    return re.sub(r"[^\w.\- ]", "", name).strip() + ".docx"
