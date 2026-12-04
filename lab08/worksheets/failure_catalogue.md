# Lab 8 — Failure catalogue

Part E · Nguyễn Minh Khang (25125018) · [Issue #83](https://github.com/khanhf-ng820/assistant_core_lab/issues/83)

| # | Failure | Category | Found by | Severity | Mitigation | Regression test |
|---|---|---|---|---|---|---|
| 1 | A thesis answer reached the UI, then rendering raised `NotImplementedError("L1")` before showing the answer or source. | UI | Nguyễn Minh Khang, [Week 7 D.4](../../docs/lab07/d4_acceptance.md) | Major | Keep the source formatter delivered by [PR #73](https://github.com/khanhf-ng820/assistant_core_lab/pull/73). The Lab 8 test submits the question in Streamlit and checks both the answer and citation `H26#5.3`. | `test_thesis_answer_renders_with_source` |
| 2 | Clicking 👍 saved the vote and displayed a toast, but both rating buttons stayed visible. | UI | Nguyễn Minh Khang, [Week 7 D.4](../../docs/lab07/d4_acceptance.md) | Minor | After a successful save, rerun the app to remove both controls and show the queued confirmation. When the save fails, leave the controls available and show a retry message. | `test_thumbs_up_hides_both_buttons_after_saving` |
| 3 | “18 credits and two retakes” returned 8,100,000 VND instead of 9,450,000 VND, the amount returned for “18 credits and 2 retakes.” | Wrong answer | Nguyễn Phúc Khánh, [BUG-7](../../docs/lab08/c2_c3_debugging_and_bugs.md#bug-7-fee-question-with-the-number-written-as-a-word-gives-a-wrong-total). Reproduced by Nguyễn Minh Khang in the Lab 7 starter. | Major | Accept simple written retake counts from zero through ten in `and/plus <count> retakes` clauses. Ask for digits when the written count in that clause is unsupported. | `test_retake_number_as_word` |

## Fail-before and pass-after evidence

The tests are in [`test_my_regressions.py`](../starter/tests/test_my_regressions.py). From `lab08/starter` in the lab environment, run `python -m pytest -q tests/test_my_regressions.py`.

| Test | Before the mitigation | After the mitigation |
|---|---|---|
| Thesis citation | Restored the Week 7 formatter from `21284b8` in a disposable copy of the Lab 8 starter. The app raised `NotImplementedError("L1")`. | The answer and source caption render in the same interaction. |
| Rating controls | Ran against the original Lab 8 UI at `3b6f14b`. The controls were still present after saving the vote. | The thank-you toast appears, and both buttons disappear in the same interaction. |
| Written retake count | Ran against the original Lab 8 parser at `3b6f14b`. Digits returned 9,450,000 VND, and words returned 8,100,000 VND. | “Two” and “2” both return 9,450,000 VND. A compound written count requests digits, and “no retakes” still returns 8,100,000 VND. |
