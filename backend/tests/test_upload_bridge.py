"""The container's chooser is completed explicitly from the outer app, never automatically."""
from types import SimpleNamespace

import pytest

from api.upload_api import BrowserUpload


class Element:
    def __init__(self):
        self.connected = True
        self.files = []
        self.frame = object()

    async def owner_frame(self):
        return self.frame

    async def evaluate(self, script):
        return {"connected": self.connected, "disabled": False, "files": self.files,
                "label": "Resume", "accept": ".pdf,.docx", "directory": False}


class Chooser:
    def __init__(self, page):
        self.page = page
        self.element = Element()
        self.received = None

    def is_multiple(self):
        return False

    async def set_files(self, files, **kwargs):
        self.received = files


def page():
    return SimpleNamespace(url="https://example.com/apply", is_closed=lambda: False)


async def test_chooser_waits_for_explicit_selection_and_is_consumed_once():
    bridge, target = BrowserUpload(), page()
    chooser = Chooser(target)
    await bridge.capture(chooser)
    request = await bridge.status(target)
    assert request["label"] == "Resume" and request["accept"] == ".pdf,.docx"
    assert chooser.received is None
    await bridge.attach(target, request["request_id"], {"name": "sample.pdf", "mimeType": "application/pdf", "buffer": b"sample"})
    assert chooser.received["name"] == "sample.pdf" and await bridge.status(target) is None
    with pytest.raises(ValueError, match="no longer"):
        await bridge.attach(target, request["request_id"], "any.pdf")


async def test_new_chooser_invalidates_old_request_and_navigation_invalidates_new_one():
    bridge, target = BrowserUpload(), page()
    await bridge.capture(Chooser(target))
    old = (await bridge.status(target))["request_id"]
    latest = Chooser(target)
    await bridge.capture(latest)
    with pytest.raises(ValueError, match="no longer"):
        await bridge.attach(target, old, "any.pdf")
    assert latest.received is None
    bridge.navigated(target, latest.element.frame)
    assert await bridge.status(target) is None


async def test_an_existing_file_and_detached_input_are_never_overwritten():
    bridge, target = BrowserUpload(), page()
    chooser = Chooser(target)
    chooser.element.files = ["existing.pdf"]
    await bridge.capture(chooser)
    request = await bridge.status(target)
    with pytest.raises(ValueError, match="already has"):
        await bridge.attach(target, request["request_id"], "any.pdf")
    assert chooser.received is None
    chooser.element.connected = False
    assert await bridge.status(target) is None


async def test_cancelling_a_stale_request_keeps_the_newer_request():
    bridge, target = BrowserUpload(), page()
    await bridge.capture(Chooser(target))
    old = (await bridge.status(target))["request_id"]
    await bridge.capture(Chooser(target))
    bridge.cancel(old)
    assert await bridge.status(target) is not None
