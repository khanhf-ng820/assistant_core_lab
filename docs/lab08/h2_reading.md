# Lab 8 — H2 reading

Owner: Đặng Xuân Phát (25125062)
Reading: `pytest` Get started; **OWASP Top 10 for LLM Applications** (`LLM01: Prompt Injection`).

1. One attack I had not thought of: **Indirect prompt injection** hidden inside external knowledge-base documents or retrieved text (as well as multilingual or encoded payloads that evade English-only keyword regexes) causes an LLM to treat untrusted retrieved data as system instructions.

2. Which of our layers would stop it: Our defense-in-depth stack stops it across multiple layers—`guard.py` filters obvious direct injections early, the `answer_v1.txt` system prompt instructs the model to treat retrieved chunks only as factual sources, `parse_draft` citation grounding rejects fabricated source IDs, and `tools.py` computes tuition deterministically in Python code rather than via the LLM.
