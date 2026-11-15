"""A Word résumé laid out as: company line, then "title | dates", then list bullets, under Word headings.
Word list items carry no bullet character and headings are free wording, so both must come from styles."""
from docx import Document

from ingestion.resume_profile_ingest import parse_resume
from ingestion.resume_text_ingest import resume_text


def word_resume(path):
    document = Document()
    for line in ("ADA LOVELACE", "Operations Leader", "Austin, TX  |  (512) 555-0100  |  ada@example.com"):
        document.add_paragraph(line)
    document.add_heading("Leadership Expertise", 1)
    document.add_paragraph("Operations | Service delivery | Incident management")
    document.add_heading("Professional Experience", 1)

    def job(company, title_line, bullets):
        document.add_paragraph(company)
        document.add_paragraph(title_line)
        for bullet in bullets:
            document.add_paragraph(bullet, style="List Bullet")

    job("Engines Ltd", "Operations Manager  |  Jun 2019 - Present",
        ["Lead four analysts supporting regional reporting.", "Standardized runbooks and escalation criteria."])
    document.add_heading("Professional Experience Continued", 1)
    job("Looms Inc", "Shift Supervisor  |  Current concurrent role", ["Develop engineers through one-on-ones."])
    job("Engines Ltd", "Support / Escalation Engineer  |  May 2016 - Jun 2019", ["Investigated production issues."])
    document.add_heading("Independent Side Work", 1)
    document.add_paragraph("Designed a calculator.", style="List Bullet")
    document.add_heading("Technical Foundation", 1)
    document.add_paragraph("Operations: Jira, SQL", style="List Bullet")
    document.add_heading("Education and Certifications", 1)
    document.add_paragraph("Certified Widget Practitioner")
    document.add_paragraph("Code School | Certificate in Software Engineering | 2025")
    document.save(path)
    return str(path)


def test_every_job_is_found_and_other_sections_stay_out_of_descriptions(tmp_path):
    result = parse_resume(resume_text(word_resume(tmp_path / "resume.docx")))
    assert (result["facts"]["first_name"], result["facts"]["last_name"]) == ("Ada", "Lovelace")  # not left in capitals
    jobs = [(j["company"], j["title"], j["start_date"], j["end_date"], j["is_current"]) for j in result["work_history"]]
    assert jobs == [("Engines Ltd", "Operations Manager", "2019-06", "", True),
                    ("Looms Inc", "Shift Supervisor", "", "", True),  # no start date on the résumé, so none is made up
                    ("Engines Ltd", "Support / Escalation Engineer", "2016-05", "2019-06", False)]
    first, second, third = (j["description"] for j in result["work_history"])
    assert first == "• Lead four analysts supporting regional reporting.\n• Standardized runbooks and escalation criteria."
    assert second == "• Develop engineers through one-on-ones."
    assert third == "• Investigated production issues."
    school = result["education"][0]
    assert (school["school"], school["degree"], school["field_of_study"], school["end_date"]) == \
        ("Code School", "Certificate", "Software Engineering", "2025")
    assert any("start date" in warning for warning in result["warnings"])


def test_a_job_title_that_contains_a_section_word_is_not_a_heading():
    text = "EXPERIENCE\nEngines Ltd\nEducation Coordinator | 2019 - 2021\n• Ran courses.\n"
    job = parse_resume(text)["work_history"][0]
    assert (job["company"], job["title"]) == ("Engines Ltd", "Education Coordinator")
