"""
Fixtures for the end-to-end tests.

`live_server` starts the app in a background process on a free port with its own
temporary database, waits for /health, and shuts it down after the session.
"""
import os
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request

import pytest


def _free_port() -> int:
    """Free TCP port, so parallel runs don't collide."""
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def _wait_until_up(url: str, timeout: float = 30.0) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=1) as resp:
                if resp.status == 200:
                    return
        except OSError:  # connection refused while uvicorn is still starting
            time.sleep(0.3)
    raise RuntimeError(f"server at {url} did not start in {timeout}s")


@pytest.fixture(scope="session")
def live_server():
    fd, db_path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    env = {**os.environ, "BILLING_DB_URL": f"sqlite:///{db_path}"}

    port = _free_port()
    proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app.main:app",
         "--port", str(port), "--log-level", "warning"],
        env=env,
    )
    base_url = f"http://127.0.0.1:{port}"
    try:
        _wait_until_up(f"{base_url}/health")
        yield base_url
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
        os.remove(db_path)
