"""The page reader must skip real secrets without dropping fields whose names merely contain the letters."""
from api.browser_api import browser
from ingestion.page_fields_ingest import scan_frame

PAGE = """<form>
  <label for="businessName">Business name</label><input id="businessName">
  <label for="addressName">Address name</label><input id="addressName">
  <label for="taxId">Tax ID</label><input id="applicantSsn">
  <label for="x">Social Security Number</label><input id="x">
  <label for="cardNumber">Number</label><input id="cardNumber">
</form>"""


async def test_only_real_secrets_are_left_out_of_the_scan():
    context = await browser._ready_context()
    page = await context.new_page()
    try:
        await page.set_content(PAGE)
        seen = {field.html_id for field in await scan_frame(page.main_frame)}
    finally:
        await browser.close()
    assert seen == {"businessName", "addressName"}
