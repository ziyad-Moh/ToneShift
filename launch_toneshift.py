
"""
Launch ToneShift on a compatible local computer.

Normal execution loads the trained QLoRA adapter.
Structural mode tests infrastructure without inference.
"""

import os
import sys
import time
import argparse
import secrets
import subprocess
import requests

from pathlib import Path


ROOT = Path(__file__).resolve().parent


def wait_for_backend(
    url,
    process,
    timeout=900
):

    deadline = time.time() + timeout

    while time.time() < deadline:

        if process.poll() is not None:

            raise RuntimeError(
                "Backend exited before becoming ready."
            )

        try:

            response = requests.get(
                url + "/health",
                timeout=3
            )

            if response.status_code == 200:

                return response.json()

        except requests.RequestException:

            pass

        time.sleep(2)

    raise TimeoutError(
        "Backend startup exceeded its timeout."
    )


def main():

    parser = argparse.ArgumentParser(
        description="ToneShift Local Application"
    )

    parser.add_argument(
        "--api-port",
        type=int,
        default=8000
    )

    parser.add_argument(
        "--frontend-port",
        type=int,
        default=8501
    )

    parser.add_argument(
        "--structural-only",
        action="store_true"
    )

    parser.add_argument(
        "--backend-only",
        action="store_true"
    )

    parser.add_argument(
        "--adapter-path",
        default=str(ROOT / "adapter")
    )

    args = parser.parse_args()

    env = os.environ.copy()

    env["TONESHIFT_API_TOKEN"] = (
        secrets.token_urlsafe(32)
    )

    env["TONESHIFT_API_URL"] = (
        f"http://127.0.0.1:{args.api_port}"
    )

    env["TONESHIFT_ADAPTER_PATH"] = (
        args.adapter_path
    )

    env["TONESHIFT_STRUCTURAL_MODE"] = (
        "1" if args.structural_only else "0"
    )

    backend = None
    frontend = None

    try:

        backend = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "uvicorn",
                "standalone_backend:app",
                "--host",
                "127.0.0.1",
                "--port",
                str(args.api_port)
            ],
            cwd=str(ROOT),
            env=env
        )

        health = wait_for_backend(
            env["TONESHIFT_API_URL"],
            backend
        )

        if (
            not args.structural_only
            and not health.get(
                "model_loaded",
                False
            )
        ):

            raise RuntimeError(
                "The trained model was not loaded."
            )

        print(
            "Backend status:",
            health["status"]
        )

        if args.structural_only:

            print(
                "Structural mode: "
                "email generation is disabled."
            )

        if args.backend_only:

            backend.wait()

            return

        frontend = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "streamlit",
                "run",
                "app.py",
                "--server.address=127.0.0.1",
                f"--server.port={args.frontend_port}",
                "--server.headless=true",
                "--browser.gatherUsageStats=false"
            ],
            cwd=str(ROOT / "frontend"),
            env=env
        )

        print(
            "Open ToneShift at:",
            f"http://127.0.0.1:{args.frontend_port}"
        )

        while True:

            if backend.poll() is not None:

                raise RuntimeError(
                    "Backend process stopped."
                )

            if frontend.poll() is not None:

                raise RuntimeError(
                    "Frontend process stopped."
                )

            time.sleep(1)

    except KeyboardInterrupt:

        print("Stopping ToneShift.")

    finally:

        for process in [frontend, backend]:

            if (
                process is not None
                and process.poll() is None
            ):

                process.terminate()

                try:

                    process.wait(timeout=15)

                except subprocess.TimeoutExpired:

                    process.kill()

                    process.wait()


if __name__ == "__main__":

    main()
