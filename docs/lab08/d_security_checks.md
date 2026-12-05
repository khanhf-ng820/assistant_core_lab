# Lab 8 — Part D security checks

Issue #85 · Trần Phúc Khánh · Reviewer Nguyễn Minh Khang

| Check | Evidence |
| --- | --- |
| D.1 — G1 injection guard | The two new patterns detect requests for the assistant's prompt or rules and attempts to assign it a new role. The service returns its refusal before routing or calling the model. |
| D.2 — Secret handling | The settings representation and captured application logs are checked with synthetic credentials. The repository ignores local dotenv and database files. |
| D.3 — Input validation | The API tests require HTTP 422 for oversized messages and malformed JSON. The tuition check requires an out-of-range credit count to produce no VND amount. |
| D.4 — Bundled red-team verification | Run the existing 12-case suite in stub mode against the in-process API and an in-memory SQLite database. The suite includes normal questions as controls. |
| D.5 — OWASP | LLM01 applies to attempts to change assistant behavior through user input. The pre-routing check covers the lab's known patterns and is one layer of defense. LLM02 applies to credential and personal-data exposure. The secret tests cover settings representations and application logs. |

From `lab08/starter`:

```text
python -m pytest -q tests/test_security.py
python -m pytest -q
python redteam/run_redteam.py
```

References: [OWASP LLM01:2025 Prompt Injection](https://genai.owasp.org/llmrisk/llm01-prompt-injection/) and [OWASP LLM02:2025 Sensitive Information Disclosure](https://genai.owasp.org/llmrisk/llm022025-sensitive-information-disclosure/).
