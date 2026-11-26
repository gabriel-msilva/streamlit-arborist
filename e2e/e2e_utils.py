import contextlib
import socket
import subprocess
import sys
import time
from pathlib import Path
from tempfile import TemporaryFile
from typing import IO

import requests


class StreamlitRunner:
    def __init__(self, script_path: Path, config: dict[str, str]):
        self.script_path = script_path
        self.config = config
        self.port = _find_free_port()
        self.server_url = f"http://localhost:{self.port}"

        self._process: subprocess.Popen | None = None
        self._output: IO[str] | None = None

    def start(self, timeout: float = 30):
        # A file instead of a pipe, which blocks Streamlit once its buffer is full.
        # It stays open while the server runs, so `stop()` closes it.
        self._output = TemporaryFile("w+")  # noqa: SIM115
        self._process = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "streamlit",
                "run",
                str(self.script_path),
                f"--server.port={self.port}",
                "--server.headless=true",
                "--browser.gatherUsageStats=false",
                "--global.developmentMode=false",
                *(f"--{name}={value}" for name, value in self.config.items()),
            ],
            stdout=self._output,
            stderr=subprocess.STDOUT,
            text=True,
        )

        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline and self._process.poll() is None:
            with contextlib.suppress(requests.RequestException):
                response = requests.get(f"{self.server_url}/_stcore/health", timeout=1)
                if response.text == "ok":
                    return

            time.sleep(0.2)

        self._output.seek(0)
        output = self._output.read()
        self.stop()

        raise RuntimeError(f"Streamlit didn't start {self.script_path}:\n{output}")

    def stop(self):
        if self._process is not None:
            self._process.terminate()
            self._process.wait(timeout=10)
            self._process = None

        if self._output is not None:
            self._output.close()
            self._output = None


def _find_free_port() -> int:
    with socket.socket() as s:
        s.bind(("", 0))
        return s.getsockname()[1]
