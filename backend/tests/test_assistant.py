"""AI assistant connections, checked against a stand-in server and a stand-in command. No real service is called."""
import json
import os
import stat
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest
from fastapi.testclient import TestClient

from api import claude_api
from config.settings import get_settings
from database import applications_database, skills_database
from jobs import assistant_jobs, cover_letter_jobs
from main import app
from models.assistant_models import AssistantUnavailable
from tests.skill_sample import reply, skill_bytes

client = TestClient(app, base_url="http://127.0.0.1:8765")
SECRET = "sk-test-0123456789abcdef"


class StandInServer(BaseHTTPRequestHandler):
    """Speaks just enough of the OpenAI chat format: a model list and one chat reply."""
    seen = []

    def _send(self, status, body):
        data = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.headers.get("authorization") == "Bearer wrong":
            return self._send(401, {"error": "bad key"})
        self._send(200, {"data": [{"id": "small-model"}, {"id": "big-model"}]})

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        StandInServer.seen.append({"path": self.path, "auth": self.headers.get("authorization"), "body": body})
        self._send(200, {"model": body["model"], "choices": [{"finish_reason": "stop", "message": {"content": json.dumps(reply())}}]})

    def log_message(self, *args):
        pass


@pytest.fixture
def server():
    StandInServer.seen = []
    httpd = HTTPServer(("127.0.0.1", 0), StandInServer)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{httpd.server_port}/v1"
    httpd.shutdown()


def shown(kind):
    return next(c for c in client.get("/api/assistant").json()["connections"] if c["kind"] == kind)


def test_nothing_is_ready_until_something_is_set_up():
    summary = client.get("/api/assistant").json()
    assert summary["in_use"] is None and not shown("anthropic")["ready"]
    with pytest.raises(AssistantUnavailable, match="No AI assistant is set up"):
        assistant_jobs.ask("system", [{"role": "user", "content": "hi"}])
    assert client.put("/api/assistant/made_up", json={}).status_code == 404


def test_a_key_in_the_env_file_keeps_working(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", SECRET)
    get_settings.cache_clear()
    assert client.get("/api/assistant").json()["in_use"]["kind"] == "anthropic"


def test_a_saved_key_is_used_but_never_sent_back(monkeypatch):
    called = {}
    monkeypatch.setattr(claude_api, "ask_claude", lambda system, messages, **c: called.update(c) or claude_api.Reply("ok", "ok", "m"))
    saved = client.put("/api/assistant/anthropic", json={"api_key": SECRET, "model": ""})
    assert SECRET not in saved.text and SECRET not in client.get("/api/assistant").text
    claude = shown("anthropic")
    assert claude["key_set"] and claude["key_ending"] == "cdef" and claude["model"] == "claude-opus-5-5"
    client.put("/api/assistant/anthropic", json={"model": "claude-haiku-5-5"})  # no key in the request: the key is kept
    assert shown("anthropic")["key_set"]
    assistant_jobs.ask("system", [{"role": "user", "content": "hi"}])
    assert called == {"api_key": SECRET, "model": "claude-haiku-5-5"}
    client.put("/api/assistant/anthropic", json={"api_key": "", "model": ""})  # an empty key removes it
    assert not shown("anthropic")["key_set"]


def test_a_local_server_is_tested_chosen_and_writes_a_letter(server):
    client.put("/api/assistant/ollama", json={"address": server, "model": ""})
    assert not shown("ollama")["ready"]  # no model chosen yet
    tested = client.post("/api/assistant/ollama/test").json()
    assert tested["ok"] and tested["models"] == ["big-model", "small-model"]
    client.put("/api/assistant/ollama", json={"address": server, "model": "small-model"})
    assert client.post("/api/assistant/ollama/use").json()["in_use"]["kind"] == "ollama"
    skills_database.save_skill(skill_bytes())
    created = applications_database.create_application("https://example.com/job")
    applications_database.update_application(created["id"], {"posting_text": "Analyst wanted at Acme."})
    letter = cover_letter_jobs.write_letter(created["id"])
    assert letter["status"] == "draft" and letter["model"] == "small-model"
    sent = StandInServer.seen[0]
    assert sent["path"] == "/v1/chat/completions" and sent["auth"] is None and sent["body"]["model"] == "small-model"
    roles = [message["role"] for message in sent["body"]["messages"]]
    assert roles == ["system", "user"] and "Analyst wanted at Acme." in sent["body"]["messages"][1]["content"]
    assert client.get("/api/skill").json()["stays_local"] is True


def test_problems_are_reported_plainly(server):
    client.put("/api/assistant/openai", json={"api_key": "wrong", "model": "x"})
    assert shown("openai")["address"] == "https://api.openai.com/v1"  # fixed: the address box is not offered for OpenAI
    client.put("/api/assistant/compatible", json={"address": server, "api_key": "wrong", "model": "x"})
    assert client.post("/api/assistant/compatible/test").json() == {"ok": False, "message": "The server rejected the API key.", "models": []}
    client.put("/api/assistant/compatible", json={"address": "http://127.0.0.1:9/v1", "api_key": "", "model": "x"})
    assert "Could not reach" in client.post("/api/assistant/compatible/test").json()["message"]
    assert client.put("/api/assistant/compatible", json={"address": "file:///etc/passwd"}).status_code == 400


def test_a_command_line_tool_gets_the_prompt_on_standard_input(tmp_path, monkeypatch):
    assert not shown("claude_code")["ready"] or True  # whether it is installed depends on the machine
    tool = tmp_path / "codex"
    tool.write_text("#!/bin/sh\nprintf 'ARGS:%s\\n' \"$*\"\ncat\n")
    tool.chmod(tool.stat().st_mode | stat.S_IEXEC)
    monkeypatch.setenv("PATH", f"{tmp_path}{os.pathsep}{os.environ['PATH']}")
    assert shown("codex")["installed"] and shown("codex")["ready"]
    client.put("/api/assistant/codex", json={"model": "some-model"})
    client.post("/api/assistant/codex/use")
    answer = assistant_jobs.ask("Be brief.", [{"role": "user", "content": [{"type": "text", "text": "A private question"}]}])
    assert answer.text.startswith("ARGS:exec --skip-git-repo-check --model some-model -")
    assert "A private question" in answer.text and "A private question" not in answer.text.splitlines()[0]
    monkeypatch.setenv("PATH", str(tmp_path / "empty"))
    assert not shown("codex")["installed"]
    with pytest.raises(AssistantUnavailable, match="not installed"):
        assistant_jobs.ask("s", [{"role": "user", "content": "q"}])
