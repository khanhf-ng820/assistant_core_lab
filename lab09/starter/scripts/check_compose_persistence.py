"""Verify the Lab 9 stack and its SQLite volume with a disposable Compose project."""

import json
import subprocess
import tempfile
import time
import uuid
from pathlib import Path
from urllib.request import Request, urlopen

STARTER = Path(__file__).resolve().parents[1]
API = "http://127.0.0.1:8000"
UI_HEALTH = "http://127.0.0.1:8501/_stcore/health"


def request(url, *, payload=None, key=None):
    headers = {}
    data = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(payload).encode("utf-8")
    if key is not None:
        headers["X-API-Key"] = key
    with urlopen(Request(url, headers=headers, data=data), timeout=5) as response:
        return response.status, response.read()


def wait_for_http(url):
    deadline = time.monotonic() + 30
    while time.monotonic() < deadline:
        try:
            status, _ = request(url)
            if status == 200:
                return
        except OSError:
            pass
        time.sleep(1)
    raise RuntimeError(f"{url} did not become healthy within 30 seconds")


def exercise_stack(directory):
    project = f"lab09-smoke-{uuid.uuid4().hex[:12]}"
    key = uuid.uuid4().hex
    compose_file = directory / "compose.yaml"
    compose_file.write_bytes((STARTER / "compose.yaml").read_bytes())
    (directory / ".env").write_text(f"LLM_PROVIDER=stub\nAPI_ADMIN_KEY={key}\n", encoding="utf-8")
    override = directory / "smoke.json"
    override.write_text(
        json.dumps(
            {
                "services": {
                    service: {"build": {"context": STARTER.as_posix()}, "image": f"{project}-{service}:check"}
                    for service in ("api", "ui")
                }
            }
        ),
        encoding="utf-8",
    )
    command = ["docker", "compose", "-p", project, "-f", str(compose_file), "-f", str(override)]

    def compose(*args, capture=False, check=True):
        return subprocess.run([*command, *args], check=check, text=True, stdout=subprocess.PIPE if capture else None)

    try:
        compose("up", "--build", "--wait", "--wait-timeout", "120")
        first_container = compose("ps", "-q", "api", capture=True).stdout.strip()
        wait_for_http(API + "/health")
        wait_for_http(UI_HEALTH)
        compose(
            "exec",
            "-T",
            "ui",
            "python",
            "-c",
            "from streamlit.testing.v1 import AppTest\n"
            "app = AppTest.from_file('ui/app.py').run()\n"
            "app.chat_input[0].set_value('hi').run()\n"
            "assert not app.exception and not app.error\n"
            "assert any('Hello!' in message.value for message in app.markdown)\n"
            "print('Streamlit answered a question through the Compose API.')",
        )
        status, raw_chat = request(API + "/v1/chat", payload={"message": "hi", "session_id": project})
        if status != 200:
            raise RuntimeError(f"POST chat returned {status}")
        feedback = {
            "request_id": json.loads(raw_chat)["request_id"],
            "rating": -1,
            "comment": "Lab 9 volume smoke test",
        }
        status, raw_feedback = request(API + "/v1/feedback", payload=feedback)
        if status != 201:
            raise RuntimeError(f"POST feedback returned {status}")
        original = json.loads(raw_feedback)
        print("API and UI ready. POST chat returned 200 and POST feedback returned 201.", flush=True)

        compose("down")
        compose("up", "--wait", "--wait-timeout", "120")
        second_container = compose("ps", "-q", "api", capture=True).stdout.strip()
        if not first_container or not second_container or first_container == second_container:
            raise RuntimeError("Compose did not recreate the API container")
        wait_for_http(API + "/health")
        wait_for_http(UI_HEALTH)
        status, raw_entries = request(API + "/v1/feedback", key=key)
        if status != 200 or original not in json.loads(raw_entries):
            raise RuntimeError("Saved feedback record disappeared after Compose down/up")
        print("Feedback persisted after Compose down/up with a new API container.", flush=True)
    except (RuntimeError, OSError, subprocess.CalledProcessError):
        compose("logs", "--no-color", check=False)
        raise
    finally:
        compose("down", "--volumes", "--rmi", "all", check=False)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="lab09-compose-") as directory:
        exercise_stack(Path(directory))
