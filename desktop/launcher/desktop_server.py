"""Runs the app's server inside the desktop app, on this computer only."""
import json
import socket
import threading
import time
import urllib.request

PREFERRED_PORT = 8765
# The browser extension looks for the app on these ports, in this order, so the app stays on one of them.
APP_PORTS = (8765, 8766, 8767, 8768, 8769)
NO_PROXY = urllib.request.build_opener(urllib.request.ProxyHandler({}))  # always talk to this computer directly


def port_is_free(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        try:
            probe.bind(("127.0.0.1", port))
            return True
        except OSError:
            return False


def choose_port(preferred: int = PREFERRED_PORT) -> int:
    """The first free port the extension looks at, otherwise any free one. 0 means any free one."""
    for port in (APP_PORTS if preferred == PREFERRED_PORT else (preferred,) if preferred else ()):
        if port_is_free(port):
            return port
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


def is_our_app(port: int, wait: float = 2.0) -> bool:
    """True when this app (not some other program) answers on the port."""
    try:
        with NO_PROXY.open(f"http://127.0.0.1:{port}/api/status", timeout=wait) as response:
            return "browser_view_port" in json.loads(response.read())
    except Exception:
        return False


class ServerThread:
    def __init__(self, port: int):
        import uvicorn

        import main  # imported only now, after the environment points it at the right folders

        config = uvicorn.Config(main.app, host="127.0.0.1", port=port, log_config=None,
                                loop="asyncio", http="h11", ws="none", lifespan="on")
        self.port = port
        self.server = uvicorn.Server(config)
        self.thread = threading.Thread(target=self.server.run, name="get-a-job-server", daemon=True)

    def start(self, wait: float = 60.0) -> bool:
        self.thread.start()
        deadline = time.monotonic() + wait
        while time.monotonic() < deadline and self.thread.is_alive():
            if is_our_app(self.port, wait=1.0):
                return True
            time.sleep(0.25)
        return False

    def stop(self) -> None:
        self.server.should_exit = True  # also closes the filling browser, through the app's shutdown step
        self.thread.join(timeout=20)
