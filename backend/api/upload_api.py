"""Bridges the container browser's file chooser to an explicit selection in the outer app."""
import asyncio
from dataclasses import dataclass
from uuid import uuid4

TARGET = """el => ({
  connected: el.isConnected, disabled: el.disabled, directory: el.hasAttribute('webkitdirectory'),
  files: Array.from(el.files || [], file => file.name), accept: el.accept || '',
  label: (el.getAttribute('aria-label') || Array.from(el.labels || [], label => label.textContent).join(' ')
    || el.name || el.id || 'File upload').replace(/\\s+/g, ' ').trim().slice(0, 160)
})"""


@dataclass
class UploadRequest:
    request_id: str
    chooser: object
    frame: object
    url: str


class BrowserUpload:
    def __init__(self):
        self.pending: UploadRequest | None = None
        self.active_page = None
        self.lock = asyncio.Lock()

    def watch(self, page):
        self.active_page = page
        self.pending = None
        page.on("filechooser", self.capture)
        page.on("framenavigated", lambda frame: self.navigated(page, frame))
        page.on("close", lambda: self.closed(page))

    async def capture(self, chooser):
        if self.active_page is not None and chooser.page != self.active_page:
            return
        # Clear the older request before awaiting: an older upload cannot win this race.
        self.pending = None
        request = UploadRequest(uuid4().hex, chooser, None, chooser.page.url)
        self.pending = request
        try:
            request.frame = await chooser.element.owner_frame()
            if not (await chooser.element.evaluate(TARGET))["connected"]:
                self.cancel(request.request_id)
        except Exception:
            self.cancel(request.request_id)

    def navigated(self, page, frame):
        if self.pending and self.pending.chooser.page == page:
            if frame == self.pending.frame or frame == getattr(page, "main_frame", None):
                self.pending = None

    def closed(self, page):
        if self.pending and self.pending.chooser.page == page:
            self.pending = None

    def cancel(self, request_id):
        # Do not clear a file the person selected directly on the application page.
        if self.pending and self.pending.request_id == request_id:
            self.pending = None

    async def status(self, current_page):
        request = self.pending
        if not request:
            return None
        if request.chooser.page != current_page or current_page.is_closed() or current_page.url != request.url:
            self.cancel(request.request_id)
            return None
        try:
            target = await request.chooser.element.evaluate(TARGET)
        except Exception:
            target = {"connected": False}
        if not target["connected"] or self.pending is not request:
            self.cancel(request.request_id)
            return None
        return {"request_id": request.request_id, "url": request.url, "label": target["label"],
                "accept": target["accept"], "existing_files": target["files"],
                "directory": target["directory"], "disabled": target["disabled"]}

    async def attach(self, current_page, request_id, files):
        async with self.lock:
            target = await self.status(current_page)
            if not target or target["request_id"] != request_id:
                raise ValueError("That upload request is no longer active. Click the site's upload button again.")
            if target["existing_files"]:
                raise ValueError("This upload already has a file. Remove it on the application page before choosing another.")
            if target["directory"] or target["disabled"]:
                raise ValueError("This control cannot accept a single document. Use the site's document upload button.")
            request = self.pending
            try:
                await request.chooser.set_files(files, timeout=5000)
            except Exception as error:
                raise ValueError("The page did not accept the file selection. Click its upload button again and retry.") from error
            self.cancel(request_id)
            return target
