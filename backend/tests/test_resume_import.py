"""Resume import uses fictional career evidence and never changes saved data in preview."""
from io import BytesIO

from docx import Document
from fastapi.testclient import TestClient

from database import profile_database
from ingestion.resume_profile_ingest import parse_resume
from main import app

client = TestClient(app, base_url="http://127.0.0.1:8765")
SAMPLE = """Ada Lovelace
ada@example.com | 512-555-0100
Austin, TX | linkedin.com/in/example
PROFESSIONAL EXPERIENCE
Operations Manager | Engines Ltd | Austin, TX
Jan 2022 – Present
• Led four analysts.
• Improved incident handoffs.
Analyst
Example Workshop
09/2018 - 12/2021
• Maintained reports.
EDUCATION
Example College
Bachelor of Science in Mathematics
2014 - 2018
SKILLS
Reporting, planning
"""


def test_extracts_multiple_jobs_dates_responsibilities_and_education():
    result = parse_resume(SAMPLE)
    assert result["facts"]["email"] == "ada@example.com"
    assert result["facts"]["first_name"] == "Ada"
    assert result["facts"]["city"] == "Austin"
    first, second = result["work_history"]
    assert (first["company"], first["title"]) == ("Engines Ltd", "Operations Manager")
    assert first["start_date"] == "2022-01" and first["is_current"]
    assert first["end_date"] == ""
    assert first["description"] == "• Led four analysts.\n• Improved incident handoffs."
    assert second["company"] == "Example Workshop" and second["title"] == "Analyst"
    assert second["start_date"] == "2018-09" and second["end_date"] == "2021-12"
    assert "SKILLS" not in second["description"]
    school = result["education"][0]
    assert school["school"] == "Example College" and school["field_of_study"] == "Mathematics"
    assert school["start_date"] == "2014" and school["end_date"] == "2018"
    assert not {"work_authorized", "gender", "needs_sponsorship", "years_experience"} & result["facts"].keys()


def test_company_first_and_inline_dates_preserve_year_precision():
    result = parse_resume("WORK HISTORY\nEngines Ltd\nSenior Analyst | 2019–2021\n• Built reports.\n")
    entry = result["work_history"][0]
    assert entry["company"] == "Engines Ltd" and entry["title"] == "Senior Analyst"
    assert entry["start_date"] == "2019" and entry["end_date"] == "2021"
    assert not entry["is_current"]


def test_ambiguous_or_undated_text_is_reported_not_fabricated():
    result = parse_resume("EXPERIENCE\nMy career story is still being written.")
    assert result["work_history"] == [] and result["warnings"]
    assert result["source_text"].endswith("written.")


def test_docx_upload_previews_then_imports_without_overwriting_or_duplicates():
    doc = Document()
    for line in SAMPLE.splitlines():
        doc.add_paragraph(line)
    file = BytesIO()
    doc.save(file)
    profile_database.save_facts({"email": "saved@example.com"})
    response = client.post("/api/resume/upload", files={"file": ("sample.docx", file.getvalue())})
    assert response.status_code == 200
    preview = response.json()["preview"]
    assert profile_database.list_entries("work_history") == []
    assert preview["existing_facts"]["email"] == "saved@example.com"
    assert client.get(f"/api/resume/{response.json()['document']['id']}").status_code == 200
    payload = {key: preview[key] for key in ("facts", "work_history", "education")}
    saved = client.post("/api/resume/import", json=payload)
    assert saved.status_code == 200
    assert saved.json()["added"]["work_history"] == 2
    assert profile_database.all_facts()["email"] == "saved@example.com"
    assert client.post("/api/resume/import", json=payload).json()["added"]["work_history"] == 0
    assert len(profile_database.list_entries("education")) == 1
    job = profile_database.list_entries("work_history")[0]
    profile_database.save_entry("work_history", {**job, "title": "Corrected job title"}, job["id"])
    assert client.post("/api/resume/import", json=payload).json()["added"]["work_history"] == 0
    assert profile_database.list_entries("work_history")[0]["title"] == "Corrected job title"


def test_unbulleted_responsibilities_do_not_become_the_next_job_header():
    result = parse_resume("EXPERIENCE\nManager - Engines Ltd | 2020 - 2022\nService delivery and team coordination.\nAnalyst\nExample Workshop\n2018 - 2019\nReporting and planning.")
    assert result["work_history"][0]["company"] == "Engines Ltd"
    assert result["work_history"][0]["description"] == "Service delivery and team coordination."
    assert result["work_history"][1]["description"] == "Reporting and planning."


def test_unreadable_and_unsupported_files_stay_available_without_fake_entries():
    response = client.post("/api/resume/upload", files={"file": ("scan.pdf", b"not a pdf")})
    assert response.status_code == 200 and response.json()["preview"]["warnings"]
    assert response.json()["preview"]["work_history"] == []
    legacy = client.post("/api/resume/upload", files={"file": ("legacy.doc", b"legacy document")}).json()
    assert legacy["document"]["filename"] == "legacy.doc" and legacy["preview"]["work_history"] == []
    assert "attachments" in legacy["preview"]["warnings"][0]
    assert client.post("/api/resume/upload", files={"file": ("empty.txt", b"")}).status_code == 400
    assert client.get("/api/resume/9999").status_code == 404


def test_import_rejects_unknown_facts_and_invalid_dates_without_partial_writes():
    response = client.post("/api/resume/import", json={
        "facts": {"email": "ada@example.com"}, "work_history": [{"company": "Engines Ltd", "start_date": "2022-99"}],
    })
    assert response.status_code == 422 and profile_database.all_facts() == {}
    response = client.post("/api/resume/import", json={"facts": {"full_name": "Invented", "made_up": "x"}})
    assert response.status_code == 200 and profile_database.all_facts() == {}
    assert client.post("/api/profile/work_history", json={"company": "Engines Ltd", "start_date": "2023", "end_date": "2020"}).status_code == 422


def test_docx_tables_keep_their_position_between_headings():
    doc = Document()
    doc.add_paragraph("Ada Lovelace")
    doc.add_paragraph("EXPERIENCE")
    table = doc.add_table(rows=1, cols=2)
    table.cell(0, 0).text = "Operations Manager | Engines Ltd"
    table.cell(0, 1).text = "Jan 2022 - Present"
    doc.add_paragraph("• Led four analysts.")
    doc.add_paragraph("EDUCATION")
    doc.add_paragraph("Example College | Bachelor of Science in Mathematics | 2018")
    stream = BytesIO()
    doc.save(stream)
    result = client.post("/api/resume/upload", files={"file": ("table.docx", stream.getvalue())}).json()["preview"]
    assert result["work_history"][0]["description"] == "• Led four analysts."
    assert result["education"][0]["school"] == "Example College"


def test_text_based_pdf_extracts_work_evidence():
    from pypdf import PdfWriter
    from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject
    writer = PdfWriter()
    page = writer.add_blank_page(width=612, height=792)
    font = DictionaryObject({NameObject("/Type"): NameObject("/Font"), NameObject("/Subtype"): NameObject("/Type1"), NameObject("/BaseFont"): NameObject("/Helvetica")})
    page[NameObject("/Resources")] = DictionaryObject({NameObject("/Font"): DictionaryObject({NameObject("/F1"): writer._add_object(font)})})
    content = DecodedStreamObject()
    content.set_data(b"BT /F1 12 Tf 40 740 Td (Ada Lovelace) Tj 0 -20 Td (EXPERIENCE) Tj 0 -20 Td (Analyst | Engines Ltd | 2020 - 2022) Tj 0 -20 Td (Led four analysts.) Tj ET")
    page[NameObject("/Contents")] = writer._add_object(content)
    stream = BytesIO()
    writer.write(stream)
    result = client.post("/api/resume/upload", files={"file": ("sample.pdf", stream.getvalue())}).json()["preview"]
    assert result["work_history"][0]["company"] == "Engines Ltd"
    assert result["work_history"][0]["description"] == "Led four analysts."
