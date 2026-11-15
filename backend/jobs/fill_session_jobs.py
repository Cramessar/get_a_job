"""Keeps track of the application tabs the app has open: one fill session per application."""
from dataclasses import dataclass, field
from urllib.parse import urlparse

from api.browser_api import browser
from api.upload_api import BrowserUpload
from api.learning_api import AnswerLearning
from config.settings import get_settings
from database import applications_database
from models.field_models import FillDecision


class SessionGone(Exception):
    """The application's browser tab is closed or was never opened in this run of the app."""


@dataclass
class FillSession:
    application_id: int
    page: object
    located: dict = field(default_factory=dict)  # field_id -> (frame, PageField, adapter)
    decisions: dict[str, FillDecision] = field(default_factory=dict)
    upload: BrowserUpload = field(default_factory=BrowserUpload)
    learning: AnswerLearning = field(init=False)

    def __post_init__(self):
        self.learning = AnswerLearning(self.application_id)


SESSIONS: dict[int, FillSession] = {}


async def open_application(url: str, application_id: int | None = None) -> dict:
    """Opens the address in a new tab. Reuses the tracker row when reopening a saved application."""
    url = url.strip()
    if urlparse(url).scheme not in ("http", "https"):
        raise ValueError("Paste the full web address of the application, starting with https://")
    page = await browser.open_tab(url)
    application = (applications_database.get_application(application_id) if application_id else None) \
        or applications_database.create_application(url)
    session = FillSession(application["id"], page)
    await _watch_page(session, page)
    SESSIONS[application["id"]] = session
    return application


async def _watch_page(session, page):
    session.page = page
    if get_settings().browser_view_port:  # the native picker remains unchanged outside Docker
        session.upload.watch(page)
    await session.learning.watch(page)
    async def watch_popup(popup):
        await _watch_page(session, popup)
    page.on("popup", watch_popup)


def get_session(application_id: int) -> FillSession:
    session = SESSIONS.get(application_id)
    if session is None or session.page.is_closed():
        SESSIONS.pop(application_id, None)
        raise SessionGone("This application's browser tab is closed. Open it again to keep filling.")
    return session


def open_application_ids() -> list[int]:
    return [key for key, session in SESSIONS.items() if not session.page.is_closed()]


def report(session: FillSession) -> list[dict]:
    return [decision.model_dump() for decision in session.decisions.values()]
