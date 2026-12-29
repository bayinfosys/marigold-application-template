"""my-application, against a stand-in for the platform's API."""

import json

import httpx
import pytest

from fastapi.testclient import TestClient


@pytest.fixture
def ask(load):
    """Sends a text to the application, with the platform answering as told."""
    main = load("my-application")

    def ask(platform, text="a long text"):
        with TestClient(main.app) as client:
            main.app.state.platform = httpx.AsyncClient(
                base_url="http://platform", transport=httpx.MockTransport(platform)
            )
            return client.post("/summarise", json={"text": text})

    return ask


def test_the_text_goes_to_the_model_and_the_summary_comes_back(ask):
    sent = []

    def platform(request):
        sent.append(json.loads(request.content))
        return httpx.Response(200, json={"choices": [{"message": {"content": "short"}}]})

    answer = ask(platform, "a long text")
    assert answer.json() == {"summary": "short"}
    assert sent[0]["messages"][-1] == {"role": "user", "content": "a long text"}


def test_a_busy_model_asks_for_another_try(ask):
    def platform(request):
        raise httpx.ReadTimeout("too slow")

    assert ask(platform).status_code == 503


def test_a_refusal_gives_the_platforms_reason(ask):
    answer = ask(lambda request: httpx.Response(409, text="did not fit on GPU"))
    assert answer.status_code == 502
    assert "did not fit on GPU" in answer.json()["detail"]
