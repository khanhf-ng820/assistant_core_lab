# Lab 9 · Part D and individual exercises

Nguyễn Minh Khang (25125018) · Rotation reviewer Đặng Xuân Phát · [Issue #97](https://github.com/khanhf-ng820/assistant_core_lab/issues/97)

## C3 · API and UI with Docker Compose

From `lab09/starter`, create `.env` from `.env.example` for a fresh checkout, then run `docker compose up --build`. Open the UI on port 8501 and the API on port 8000. Compose starts the UI after the API health check succeeds. Streamlit reaches FastAPI at `http://api:8000` on the Compose network. The API stores SQLite at `/data/assistant.db` on the `assistant-data` volume.

## Feedback persistence check

With Docker running and host ports 8000 and 8501 available, run `python scripts/check_compose_persistence.py` from `lab09/starter`. It builds both services in an isolated Compose project and uses sample input and a temporary admin key. It checks the Streamlit health endpoint and submits a question through the Streamlit app inside the UI container. It then creates a chat and a feedback row over HTTP, runs `docker compose down` followed by `docker compose up`, verifies that the API container changed and compares the complete feedback response with the row returned after restart. The script removes its disposable project and volume after verification.

The root workflow's Docker job runs this check and verifies that the Part B `hello-api:1.0` image serves its OpenAPI endpoint.

## H2 · Twelve-Factor reading

**V. Build, release, run.** We can ship API and UI images once per commit, then pair a selected image version with deployment configuration at runtime so that changing an endpoint or rolling back a release requires no image rebuild. [Build, release, run](https://12factor.net/build-release-run)

**X. Dev/prod parity.** Running the same Compose services, service names, health checks and SQLite volume layout on a laptop and in Linux CI exposes networking and persistence differences before release. [Dev/prod parity](https://12factor.net/dev-prod-parity)
