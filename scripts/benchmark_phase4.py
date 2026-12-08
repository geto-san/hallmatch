"""Run the registered browser benchmark against an isolated loopback SQLite server."""

import os
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]


def main():
    with (
        tempfile.TemporaryDirectory(prefix="hallmatch-p4-") as tmp,
        socket.socket() as sock,
    ):
        sock.bind(("127.0.0.1", 0))
        sock.listen()
        url = f"http://127.0.0.1:{sock.getsockname()[1]}"
        env = {**os.environ, "HALLMATCH_DATABASE_URL": f"sqlite:///{tmp}/bench.db"}
        for key in ("HALLMATCH_OPERATOR_KEY", "HALLMATCH_REVIEWER_KEY"):
            env.pop(key, None)
        import secrets

        env["HALLMATCH_OPERATOR_KEY"] = secrets.token_urlsafe(24)
        process = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "uvicorn",
                "--app-dir",
                "src",
                "--fd",
                str(sock.fileno()),
                "--log-level",
                "warning",
                "hallmatch.web:app",
            ],
            cwd=ROOT,
            pass_fds=(sock.fileno(),),
            env=env,
        )
        try:
            for _ in range(100):
                if process.poll() is not None:
                    raise RuntimeError("Benchmark server exited during start-up.")
                try:
                    with urlopen(url + "/api/example", timeout=1):
                        break
                except (TimeoutError, URLError):
                    time.sleep(0.05)
            else:
                raise RuntimeError("Benchmark server did not start.")
            if sys.argv[1:] == ["--housing-workflow"]:
                subprocess.run(
                    ["node", "scripts/browser_housing.mjs", url],
                    cwd=ROOT,
                    env=env,
                    check=True,
                )
                return
            subprocess.run(
                [
                    "node",
                    "scripts/benchmark_browser.mjs",
                    url,
                    tmp,
                    sys.argv[1]
                    if len(sys.argv) > 1
                    else "results/housing/browser-trials.json",
                ],
                cwd=ROOT,
                env=env,
                check=True,
            )
        finally:
            process.terminate()
            process.wait(timeout=15)


if __name__ == "__main__":
    main()
