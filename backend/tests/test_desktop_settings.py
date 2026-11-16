"""Settings the Windows desktop app relies on: where the website files are, and using the installed Edge."""
import subprocess
import sys

from api import browser_api, command_api
from config.settings import REPO_ROOT, get_settings


def test_website_folder_defaults_to_the_build_and_can_be_moved(monkeypatch, tmp_path):
    assert get_settings().website_dir == REPO_ROOT / "frontend" / "dist"
    monkeypatch.setenv("GAJ_WEBSITE_DIR", str(tmp_path))
    get_settings.cache_clear()
    assert get_settings().website_dir == tmp_path


def test_an_installed_browser_can_be_used_by_name(monkeypatch):
    monkeypatch.delenv("GAJ_BROWSER_PATH", raising=False)
    monkeypatch.setenv("GAJ_BROWSER_CHANNEL", "msedge")
    get_settings.cache_clear()
    options = browser_api.launch_options(get_settings())
    assert options["channel"] == "msedge" and "executable_path" not in options
    assert "Microsoft Edge" in browser_api._why(RuntimeError("missing"), get_settings())
    monkeypatch.setenv("GAJ_BROWSER_PATH", "/opt/browser")
    get_settings.cache_clear()
    assert browser_api.launch_options(get_settings())["executable_path"] == "/opt/browser"  # an exact path wins


def test_a_command_runs_by_its_full_path_without_a_console_window(monkeypatch, tmp_path):
    seen = {}
    monkeypatch.setattr(command_api.shutil, "which", lambda name: str(tmp_path / f"{name}.cmd"))
    def fake_run(run, **options):
        seen.update(run=run, options=options)
        return subprocess.CompletedProcess(run, 0, stdout="ok", stderr="")
    monkeypatch.setattr(command_api.subprocess, "run", fake_run)
    monkeypatch.setattr(command_api.sys, "platform", "win32")
    command_api.ask_command("s", [{"role": "user", "content": "q"}], command=["claude", "-p", "{model}"], model="", label="Claude Code")
    assert seen["run"] == [str(tmp_path / "claude.cmd"), "-p"]  # Windows cannot start a .cmd tool by its bare name
    assert seen["options"]["creationflags"] == getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
