"""Runs the app's server inside the desktop app, on this computer only."""
import json
import socket
import threading
import time
import urllib.request

PREFERRED_PORT = 8765
NO_PROXY = urllib.request.build_opener(urllib.request.ProxyHandler({}))  # always talk to this computer directly


def port_is_free(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        try:
            probe.bind(("127.0.0.1", port))
            return True
        except OSError:
            return False


def choose_port(preferred: int = PREFERRED_PORT) -> int:
    """The preferred port if it is free, otherwise any free one. 0 means any free one."""
    if preferred and port_is_free(preferred):
        return preferred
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
