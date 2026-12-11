# Lab 9 homework — simulate a failed release

1. Create a branch `test/failed-release`.
2. Break something on purpose (choose one):
   - change an expected value in a test so it fails, or
   - put a wrong type in `.env.example` and a test that loads it, or
   - add a ruff error (an unused import).
3. Open a pull request. Watch GitHub Actions.

| Question | Your answer |
|---|---|
| Which job failed? At which step? | `CI / lab09` job, at step `Lab 9 starter tests` (`python -m pytest -q`). |
| Paste the key error line from the log | `FAILED tests/test_tools.py::test_tuition_value - assert 9450000 == 9450001` |
| Did the `docker` job run? Why / why not? | No — `CI / docker` was skipped (`Skipped now`) because `.github/workflows/ci.yml` sets `needs: lab09`, blocking image builds and smoke tests whenever `lab09` fails. |
| Could this change be merged with branch protection on? | No — merging is blocked (`Merging is blocked`: branch protection requires an approving review, and required status checks on `main` block merging while `lab09` is red). |
| How did you fix it (commit link)? | Restored expected value `9_450_001` back to `9_450_000` in `lab09/starter/tests/test_tools.py` ([`a8e7312`](https://github.com/khanhf-ng820/assistant_core_lab/commit/a8e73122a828f18845563be68eb0c83673f4fce1)). |

## Screenshots

### Red run (`CI / lab09` failing, `CI / docker` skipped)
![Red CI run — lab09 failing, docker skipped](../../docs/lab09/screenshots/h1-red-run.png)

### Green run (after fix [`a8e7312`](https://github.com/khanhf-ng820/assistant_core_lab/commit/a8e73122a828f18845563be68eb0c83673f4fce1))
_Screenshot pending — save `docs/lab09/screenshots/h1-green-run.png` after the green GitHub Actions run completes._
