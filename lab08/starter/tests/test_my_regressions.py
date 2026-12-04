"""Lab 8 Part E: regression tests for findings from the Week 7 assistant."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from assistant_core.models import Message
from ui.api_client import AssistantClient, ChatResult

APP_PATH = str(Path(__file__).resolve().parents[1] / "ui" / "app.py")
THESIS_QUESTION = "Can I register my thesis with 118 credits?"
THESIS_ANSWER = "Thesis registration requires at least 120 accumulated credits."
THESIS_SOURCE = "H26#5.3"
THESIS_TITLE = "5.3 Thesis registration"


@pytest.fixture
def thesis_app(monkeypatch):
    def answer(self, message, session_id):
        assert message == THESIS_QUESTION
        return ChatResult(
            ok=True,
            answer=THESIS_ANSWER,
            sources=[{"id": THESIS_SOURCE, "title": THESIS_TITLE}],
            request_id="thesis-response",
        )

    monkeypatch.setattr(AssistantClient, "healthy", lambda self: True)
    monkeypatch.setattr(AssistantClient, "ask", answer)
    return AppTest.from_file(APP_PATH).run()


def test_example_greeting_still_works(service):
    """Example: a control case that must never break."""
    assert "Hello" in service.handle(Message(text="hi")).answer


def test_thesis_answer_renders_with_source(thesis_app):
    thesis_app.chat_input[0].set_value(THESIS_QUESTION).run()

    assert not thesis_app.exception
    assert THESIS_ANSWER in [message.value for message in thesis_app.markdown]
    assert f"Sources: {THESIS_SOURCE} — {THESIS_TITLE}" in [caption.value for caption in thesis_app.caption]


def test_thumbs_up_hides_both_buttons_after_saving(thesis_app, monkeypatch):
    votes = []

    def save_vote(self, request_id, rating):
        votes.append((request_id, rating))
        return True

    monkeypatch.setattr(AssistantClient, "send_feedback", save_vote)
    thesis_app.chat_input[0].set_value(THESIS_QUESTION).run()
    vote_buttons = {button.label: button for button in thesis_app.button if button.label in {"👍", "👎"}}
    assert vote_buttons.keys() == {"👍", "👎"}

    vote_buttons["👍"].click().run()

    assert not thesis_app.exception
    assert votes == [("thesis-response", 1)]
    assert [toast.value for toast in thesis_app.get("toast")] == ["Thanks for your feedback!"]
    assert not any(button.label in {"👍", "👎"} for button in thesis_app.button)


def test_retake_number_as_word(service):
    verbal = service.handle(Message(text="tuition for 18 credits and two retakes"))
    numeric = service.handle(Message(text="tuition for 18 credits and 2 retakes"))

    assert verbal.answer == numeric.answer == "Your tuition is 9,450,000 VND."

    no_retakes = service.handle(Message(text="tuition for 18 credits and no retakes"))
    assert no_retakes.answer == "Your tuition is 8,100,000 VND."

    compound_count = service.handle(Message(text="tuition for 18 credits and twenty-two retakes"))
    assert compound_count.answer == "Please use digits for retake credits, for example 2 retakes."
