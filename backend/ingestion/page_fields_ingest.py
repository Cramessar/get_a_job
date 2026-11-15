"""Reads the form on a browser page into our standard field rows."""
import json
import re
from pathlib import Path

from models.field_models import PageField

RULES = json.loads((Path(__file__).parents[1] / "normalization/alias_maps/learning_rules.json").read_text())
RAW_SCAN = (Path(__file__).parent / "page_scan.js").read_text(encoding="utf8")
SCAN_SCRIPT = "() => (" + RAW_SCAN + ")(" + json.dumps({"privateFields": RULES["private_fields"]}) + ")"
NOT_A_FORM = re.compile(r"recaptcha|hcaptcha|captcha|about:blank|googletagmanager|doubleclick", re.IGNORECASE)


def form_frames(page) -> list:
    """The page itself plus any embedded frame that could hold the form. Captcha frames are skipped."""
    return [frame for frame in page.frames
            if frame == page.main_frame or (frame.url and not NOT_A_FORM.search(frame.url))]


async def scan_frame(frame) -> list[PageField]:
    try:
        found = await frame.evaluate(SCAN_SCRIPT)
    except Exception:  # the frame went away or refused scripts: it holds nothing we can fill
        return []
    return [PageField(**row) for row in found]
