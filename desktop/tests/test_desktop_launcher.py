"""The desktop launcher's decisions, checked without Windows. The Windows build is checked by its self-test in CI."""
import socket
from pathlib import Path

import app_window
import desktop_paths
import desktop_server


def test_data_lives_in_the_users_app_data_folder(tmp_path):
    assert desktop_paths.data_dir({"LOCALAPPDATA": r"C:\Users\ada\AppData\Local"}) == Path(r"C:\Users\ada\AppData\Local") / "GetAJob"


def test_settings_point_at_the_owners_data_and_edge_but_never_override(tmp_path):
    env = {"LOCALAPPDATA": str(tmp_path)}
    folder = desktop_paths.prepare_environment(env)
    assert folder == tmp_path / "GetAJob" / "data" and folder.is_dir()
    assert env["GAJ_DATA_DIR"] == str(folder) and env["GAJ_BROWSER_CHANNEL"] == "msedge"
    assert Path(env["GAJ_WEBSITE_DIR"]).name in ("dist", "website")
    mine = {"LOCALAPPDATA": str(tmp_path), "GAJ_DATA_DIR": str(tmp_path / "mine"), "GAJ_BROWSER_PATH": "/opt/browser"}
    desktop_paths.prepare_environment(mine)
    assert mine["GAJ_DATA_DIR"] == str(tmp_path / "mine") and "GAJ_BROWSER_CHANNEL" not in mine


def test_edge_is_found_in_its_usual_places(tmp_path):
    env = {"PROGRAMFILES(X86)": str(tmp_path / "x86"), "PROGRAMFILES": str(tmp_path / "pf"), "LOCALAPPDATA": str(tmp_path / "local")}
    assert desktop_paths.find_edge(env) is None
    edge = tmp_path / "pf" / "Microsoft" / "Edge" / "Application" / "msedge.exe"
    edge.parent.mkdir(parents=True)
    edge.write_text("")
    assert desktop_paths.find_edge(env) == edge


def test_a_busy_port_is_avoided_and_any_free_port_is_a_real_number():
    with socket.socket() as busy:
        busy.bind(("127.0.0.1", 0))
        busy.listen()
        taken = busy.getsockname()[1]
        chosen = desktop_server.choose_port(taken)
        assert chosen != taken and desktop_server.port_is_free(chosen)
        assert not desktop_server.is_our_app(taken, wait=0.5)  # something else is on that port
    assert desktop_server.choose_port(0) > 0


def test_the_window_is_an_edge_app_window_with_its_own_profile(tmp_path):
    command = app_window.window_command(Path("msedge.exe"), "http://127.0.0.1:8765/", tmp_path)
    assert command[:3] == ["msedge.exe", "--app=http://127.0.0.1:8765/", f"--user-data-dir={tmp_path}"]


def test_opening_runs_the_app_until_the_window_closes_and_a_second_open_reuses_it(tmp_path, monkeypatch):
    import get_a_job_desktop
    from config.settings import get_settings

    for name in ("GAJ_DATA_DIR", "GAJ_WEBSITE_DIR", "GAJ_BROWSER_CHANNEL"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    monkeypatch.setenv("GAJ_BROWSER_PATH", "/not/used")  # the window is replaced below; no browser starts
    get_settings.cache_clear()
    port_file = tmp_path / "GetAJob" / "running-port.txt"
    seen = []

    def window(edge, url, profile):
        port = int(url.rsplit(":", 1)[1].strip("/"))
        seen.append((url, desktop_server.is_our_app(port), port_file.read_text() if port_file.exists() else ""))
        if len(seen) == 1:  # while the first window is open, open the app a second time
            assert get_a_job_desktop.run() == 0
    monkeypatch.setattr(get_a_job_desktop, "show_until_closed", window)
    assert get_a_job_desktop.run() == 0
    first, second = seen
    assert first[1] and first[2] == first[0].rsplit(":", 1)[1].strip("/")  # server up, port recorded
    assert second[0] == first[0]  # the second open showed the same app instead of starting another
    assert not port_file.exists() and not desktop_server.is_our_app(int(first[2]), wait=0.5)  # stopped after closing
    get_settings.cache_clear()


def test_the_app_stays_on_the_ports_the_extension_looks_at():
    taken = []
    try:
        for port in desktop_server.APP_PORTS[:2]:
            if not desktop_server.port_is_free(port):
                return  # this machine is already using them; nothing to check here
            holder = socket.socket()
            holder.bind(("127.0.0.1", port))
            holder.listen()
            taken.append(holder)
        assert desktop_server.choose_port() == desktop_server.APP_PORTS[2]
    finally:
        for holder in taken:
            holder.close()
