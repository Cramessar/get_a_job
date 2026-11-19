"""Checks a built desktop app from the inside: run as "GetAJob.exe --self-test <report file>".
Uses a made-up person and a form served on this computer. Nothing is sent anywhere."""
import io
import json
import tempfile
import threading
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from zoneinfo import ZoneInfo

from desktop_server import NO_PROXY

FORM = (b"<!doctype html><html><head><title>Test form</title></head><body><form>"
        b'<label for="fn">First name</label><input id="fn">'
        b'<label for="em">Email</label><input id="em" type="email"></form></body></html>')


class FormPage(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("content-type", "text/html")
        self.end_headers()
        self.wfile.write(FORM)

    def log_message(self, *args):
        pass


def _call(port, path, body=None, method=None, form=None):
    data, headers = None, {}
    if body is not None:
        data, headers = json.dumps(body).encode(), {"content-type": "application/json"}
    if form is not None:
        data, headers = form
    request = urllib.request.Request(f"http://127.0.0.1:{port}{path}", data=data, headers=headers, method=method)
    with NO_PROXY.open(request, timeout=120) as response:
        raw = response.read()
    return json.loads(raw) if raw[:1] in (b"{", b"[") else raw.decode("utf8", "replace")


def _resume_upload() -> tuple[bytes, dict]:
    from docx import Document

    document = Document()
    for line in ("Ada Lovelace", "ada@example.com", "EXPERIENCE", "Engines Ltd", "Analyst | 2019 - 2021"):
        document.add_paragraph(line)
    content = io.BytesIO()
    document.save(content)
    boundary = "gaj-self-test"
    body = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"resume.docx\"\r\n"
            "Content-Type: application/octet-stream\r\n\r\n").encode() + content.getvalue() + f"\r\n--{boundary}--\r\n".encode()
    return body, {"content-type": f"multipart/form-data; boundary={boundary}"}


class Report(list):
    """The report file is written line by line, so a build that hangs still shows how far it got."""

    def __init__(self, path: str):
        super().__init__()
        self.file = open(path, "w", encoding="utf8", buffering=1)

    def append(self, line: str) -> None:
        super().append(line)
        self.file.write(line + "\n")


def run_checks(port: int, lines: list) -> list[str]:
    """Each check adds a line to the report; any failure raises."""
    # One thread per connection: a browser that keeps a spare connection open cannot block shutting down.
    page = ThreadingHTTPServer(("127.0.0.1", 0), FormPage)
    page.daemon_threads = True
    threading.Thread(target=page.serve_forever, daemon=True).start()
    try:
        assert '<div id="root">' in _call(port, "/"), "the website was not served"
        lines.append("ok   website served")
        with NO_PROXY.open(f"http://127.0.0.1:{port}/api/extension/download", timeout=30) as response:
            assert b"get-a-job-extension/manifest.json" in response.read(), "the extension is missing from the app"
        lines.append("ok   browser extension included")
        assert len(_call(port, "/api/assistant")["connections"]) >= 5, "assistant list missing"
        ZoneInfo("America/New_York")
        lines.append("ok   assistant list and time zones load")
        preview = _call(port, "/api/resume/upload", form=_resume_upload())["preview"]
        assert preview["work_history"] and preview["work_history"][0]["company"] == "Engines Ltd", "résumé not read"
        lines.append("ok   Word résumé read")
        _call(port, "/api/profile/facts", {"first_name": "Ada", "email": "ada@example.com"}, method="PUT")
        opened = _call(port, "/api/fill/open", {"url": f"http://127.0.0.1:{page.server_port}/form"})
        report = _call(port, f"/api/fill/{opened['id']}/fill", {}, method="POST")["report"]
        filled = {row["label"]: row["status"] for row in report}
        assert filled == {"First name": "filled", "Email": "filled"}, f"form not filled: {filled}"
        lines.append("ok   test form filled in the app's browser")
    finally:
        page.shutdown()
    return lines


def self_test(report_path: str) -> int:
    import os

    from desktop_paths import prepare_environment
    from desktop_server import ServerThread, choose_port

    os.environ["GAJ_DATA_DIR"] = tempfile.mkdtemp(prefix="gaj-self-test-")  # never the owner's real data
    os.environ["GAJ_HEADLESS"] = "1"
    prepare_environment()
    lines, code, server = Report(report_path), 1, None
    try:
        lines.append("..   starting the server")
        server = ServerThread(choose_port(0))
        assert server.start(), "the server did not start"
        lines.append("ok   server started")
        run_checks(server.port, lines)
        code = 0
    except BaseException as error:  # the report must say what failed, whatever it was
        lines.append(f"FAIL {type(error).__name__}: {error}")
    finally:
        if server is not None:
            server.stop()
        lines.append("done" if code == 0 else "done, with a failure")
        lines.file.close()
    return code
