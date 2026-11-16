"""The Windows desktop app: starts Get a job on this computer and shows it in its own window.
Closing the window stops the app. "--self-test <report file>" checks a build instead."""
import logging
import sys

from app_window import message, show_until_closed
from desktop_paths import find_edge, prepare_environment
from desktop_server import ServerThread, choose_port, is_our_app


def _log_to_file(folder) -> None:
    """A windowed app has nowhere to print, so everything goes to a log file the owner can send for help."""
    logs = folder.parent / "logs"
    logs.mkdir(parents=True, exist_ok=True)
    stream = open(logs / "desktop.log", "a", encoding="utf8", buffering=1)
    if getattr(sys, "frozen", False):
        sys.stdout = sys.stderr = stream
    logging.basicConfig(stream=stream, level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")


def run() -> int:
    folder = prepare_environment()
    _log_to_file(folder)
    port_file = folder.parent / "running-port.txt"
    known = port_file.read_text().strip() if port_file.exists() else ""
    edge = find_edge()
    window_profile = folder.parent / "app-window"
    if known.isdigit() and is_our_app(int(known)):  # already running: just show it again
        show_until_closed(edge, f"http://127.0.0.1:{known}/", window_profile)
        return 0
    server = ServerThread(choose_port())
    if not server.start():
        message("Get a job could not start. Restart your computer and try again.\n\n"
                f"If it keeps happening, the details are in {folder.parent / 'logs' / 'desktop.log'}")
        return 1
    port_file.write_text(str(server.port))
    try:
        show_until_closed(edge, f"http://127.0.0.1:{server.port}/", window_profile)
    finally:
        port_file.unlink(missing_ok=True)
        server.stop()
    return 0


def main() -> int:
    import os

    for name in ("stdout", "stderr"):  # a windowed app starts with none; libraries expect somewhere to write
        if getattr(sys, name) is None:
            setattr(sys, name, open(os.devnull, "w", encoding="utf8"))
    if len(sys.argv) >= 3 and sys.argv[1] == "--self-test":
        from self_test import self_test

        return self_test(sys.argv[2])
    try:
        return run()
    except Exception as error:  # last resort: tell the person instead of vanishing
        logging.exception("The desktop app stopped")
        message(f"Get a job stopped unexpectedly: {error}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
