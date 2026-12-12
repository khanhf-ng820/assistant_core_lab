# Lab 9 — H2 reading

Owner: Đặng Xuân Phát (25125062)
Reading: Docker *Get started* (first two parts); GitHub Actions *Quickstart*; The Twelve-Factor App — **V. Build, release, run** and **X. Dev/prod parity**.

1. Our project follows **V. Build, release, run** by separating immutable image builds (`Dockerfile` and `Dockerfile.ui`, tagged per commit as `study-assistant-api:${{ github.sha }}` in CI), versioned releases combining an image tag with environment-specific `.env` config, and container runtime (`docker compose up`) so rollbacks simply re-run a previous image tag.

2. It also maintains **X. Dev/prod parity** by running the exact same API and UI container images across development, staging, and production (with only `.env` changing between environments) and verifying every pull request on a clean Linux GitHub Actions runner before merge.
