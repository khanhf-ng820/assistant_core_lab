# Lab 8 — Part B (BUG-1–BUG-3) & Part C.1 (Debugger Demo)

**Owner:** Lý Tuấn Kiệt (25125022)  
**Reviewer:** Trần Phúc Khánh (25125020)  
**Issue:** #81  
**Date:** 2026-12-04

---

## Part B — Reproducing & Fixing Three Seeded Bugs (`lab08/practice/`)

Files modified:
- `lab08/practice/grades_utils.py`
- `lab08/practice/test_grades_utils.py`

### Summary Table

| Bug ID | Function | Root Cause | Fix Applied | Regression Test | Revert Verification |
|---|---|---|---|---|---|
| **BUG-1** | `average(scores)` | Divided `sum(scores) / len(scores)` without checking for an empty list, raising `ZeroDivisionError`. | Added early return `if not scores: return 0.0`. | `test_bug1_average_empty` | Reverting guard caused `test_bug1_average_empty` to fail with `ZeroDivisionError` (`1 failed, 6 passed`). |
| **BUG-2** | `top_n(scores, n)` | Off-by-one slice `ranked[: n - 1]` returned `n - 1` names instead of `n` (and `[]` when `n == 1`). | Guarded `if n <= 0: return []` and changed slice to `ranked[:n]`. | `test_bug2_top_n_returns_n` | Reverting to `ranked[: n - 1]` caused `test_bug2_top_n_returns_n` to fail with `AssertionError` (`1 failed, 6 passed`). |
| **BUG-3** | `add_grade(name, grade, book)` | Mutable default argument `book: dict[str, list[float]] = {}` shared the same dictionary across calls when `book` was omitted. | Changed default to `book: dict[str, list[float]] | None = None` and initialized `if book is None: book = {}`. | `test_bug3_add_grade_new_book_each_time` | Reverting to `book = {}` caused `test_bug3_add_grade_new_book_each_time` to fail with `AssertionError` (`1 failed, 6 passed`). |

### Red Phase Output (Tests Added Before Fixes)

Command run from `lab08/practice/`:

```bash
python -m pytest -v test_grades_utils.py
```

```text
test_grades_utils.py::test_average_happy PASSED                          [ 14%]
test_grades_utils.py::test_top_n_happy PASSED                            [ 28%]
test_grades_utils.py::test_add_grade_happy PASSED                        [ 42%]
test_grades_utils.py::test_letter PASSED                                 [ 57%]
test_grades_utils.py::test_bug1_average_empty FAILED                     [ 71%]
test_grades_utils.py::test_bug2_top_n_returns_n FAILED                   [ 85%]
test_grades_utils.py::test_bug3_add_grade_new_book_each_time FAILED      [100%]
========================= 3 failed, 4 passed in 0.11s =========================
```

### Green Phase Output (All Fixes Applied & Restored)

```text
test_grades_utils.py::test_average_happy PASSED                          [ 14%]
test_grades_utils.py::test_top_n_happy PASSED                            [ 28%]
test_grades_utils.py::test_add_grade_happy PASSED                        [ 42%]
test_grades_utils.py::test_letter PASSED                                 [ 57%]
test_grades_utils.py::test_bug1_average_empty PASSED                     [ 71%]
test_grades_utils.py::test_bug2_top_n_returns_n PASSED                   [ 85%]
test_grades_utils.py::test_bug3_add_grade_new_book_each_time PASSED      [100%]
============================== 7 passed in 0.03s ==============================
```

---

## Part C.1 — Debugger Demo (Breakpoints, Step Into, Local State & Call Stack)

### VS Code / IDE Workflow

1. Set breakpoints in `lab08/practice/grades_utils.py` (`top_n` line 20 and `add_grade` line 28) or `lab08/starter/src/assistant_core/service.py` (`AssistantService.handle` line 45 and `_fee` line 71).
2. Launch via **Run and Debug** (or `python -m pdb ...`).
3. Use **Step Over** (`n`), **Step Into** (`s`), **Inspect Locals / Watch** (`p <expr>`), and **Call Stack** (`w`) to verify state before returning.

### Demo 1 — `pdb` Stepping Through `lab08/practice/grades_utils.py`

Command run from `lab08/practice/`:

```bash
python -m pdb -m pytest -s -q test_grades_utils.py -k "test_bug2 or test_bug3"
```

Observed `pdb` session (breakpoints on `grades_utils.top_n` and `grades_utils.add_grade`):

```text
(Pdb) Breakpoint 1 at d:\hcmus\26 semester i\computational thinking\assistant_core_lab\lab08\practice\grades_utils.py:20
(Pdb) Breakpoint 2 at d:\hcmus\26 semester i\computational thinking\assistant_core_lab\lab08\practice\grades_utils.py:28
(Pdb) > ...\grades_utils.py(20)top_n()
-> if n <= 0:
(Pdb) p scores
{'Student1': 1.0, 'Student2': 2.0, ..., 'Student10': 10.0}
(Pdb) p n
3
(Pdb) n
(Pdb) n
(Pdb) p ranked
['Student10', 'Student9', 'Student8', 'Student7', 'Student6', 'Student5', 'Student4', 'Student3', 'Student2', 'Student1']
(Pdb) p ranked[:n]
['Student10', 'Student9', 'Student8']
(Pdb) c
> ...\grades_utils.py(28)add_grade()
-> if book is None:
(Pdb) p name, grade, book
'An', 8.0, None
(Pdb) n
(Pdb) n
(Pdb) p book, id(book)
{}, 2179717545920
(Pdb) c
> ...\grades_utils.py(28)add_grade()
-> if book is None:
(Pdb) p name, book
'Binh', None
(Pdb) n
(Pdb) n
(Pdb) p book, id(book)
{}, 2181836834496
2 passed, 5 deselected in 0.03s
```

What this proved:
- `top_n` sorts all 10 students descending and slices `ranked[:3]` cleanly (`['Student10', 'Student9', 'Student8']`).
- Each omitted `book` argument enters `add_grade` with `book is None` and receives a fresh dictionary (`id` `2179717545920` vs `2181836834496`).

### Demo 2 — `pdb` Stepping Through `lab08/starter/src/assistant_core/service.py` & `tools.py`

Command run from `lab08/starter/` with `PYTHONPATH=src`:

```bash
python -m pdb -m assistant_core "tuition for 18 credits and 2 retake"
```

Observed `pdb` session (breakpoints at `service.py:45`, `tools.py:15`, `service.py:72`, and `service.py:75`):

```text
(Pdb) Breakpoint 1 at ...\assistant_core\service.py:45
(Pdb) Breakpoint 2 at ...\assistant_core\tools.py:15
(Pdb) Breakpoint 3 at ...\assistant_core\service.py:72
(Pdb) Breakpoint 4 at ...\assistant_core\service.py:75
(Pdb) > ...\service.py(45)handle()
-> intent = route(msg.text, self.offices.names)
(Pdb) p msg.text
'tuition for 18 credits and 2 retake'
(Pdb) n
(Pdb) p intent
<Intent.FEE: 'fee'>
(Pdb) c
> ...\tools.py(15)parse_credits()
-> others = numbers.copy()
(Pdb) p retake
<re.Match object; span=(27, 35), match='2 retake'>
(Pdb) p numbers
[18, 2]
(Pdb) p retake_n
2
(Pdb) w
  c:\python313\lib\bdb.py(660)run()
  ...\assistant_core\__main__.py(40)<module>()
  ...\assistant_core\__main__.py(29)main()
  ...\assistant_core\service.py(46)handle()
  ...\assistant_core\service.py(62)_dispatch()
  ...\assistant_core\service.py(71)_fee()
> ...\assistant_core\tools.py(15)parse_credits()
(Pdb) c
> ...\service.py(72)_fee()
-> total = tuition(credits, retake, s.credit_rate_vnd, s.retake_multiplier, s.max_credits)
(Pdb) p (credits, retake)
(18, 2)
(Pdb) c
> ...\service.py(75)_fee()
-> return Response(answer=f"Your tuition is {total:,} VND.", intent=Intent.FEE)
(Pdb) p total
9450000
Your tuition is 9,450,000 VND.
```

Follow-up `pdb` trace on word-number input `"tuition for 18 credits and two retakes"` at `tools.py:15`:

```text
(Pdb) > ...\tools.py(15)parse_credits()
-> others = numbers.copy()
(Pdb) p text
'tuition for 18 credits and two retakes'
(Pdb) p retake
None
(Pdb) p numbers
[18]
(Pdb) p retake_n
0
Your tuition is 8,100,000 VND.
```

What this proved:
- The call stack cleanly traces `__main__.main` -> `AssistantService.handle` -> `_dispatch` -> `_fee` -> `parse_credits`.
- Inspecting locals inside `parse_credits` immediately reveals why `"two retakes"` drops retake credits (`retake` regex `r"(\d+)\s*retake"` returns `None`, so `retake_n` stays `0`).
