"""The language model is off unless someone switches it on (B0.2, D31), and a wrong setting never stops the copilot."""
from __future__ import annotations

import logging

import pytest

from backend.agent import providers
from backend.agent.providers import GeminiStream, OllamaStream, make_provider, settings


def test_the_default_is_no_model():
    assert settings()["default_provider"] == "none" and make_provider({}) is None


def test_a_local_or_cloud_model_has_to_be_chosen():
    local = make_provider({"ANUMAAN_LLM_PROVIDER": "qwen"})
    assert isinstance(local, OllamaStream) and local.model == settings()["providers"]["qwen"]["model"]
    other = make_provider({"ANUMAAN_LLM_PROVIDER": "local-other", "ANUMAAN_LLM_MODEL_ID": "my-model"})
    assert isinstance(other, OllamaStream) and other.model == "my-model"


@pytest.mark.parametrize("env", [{"ANUMAAN_LLM_PROVIDER": "gpt"}, {"ANUMAAN_LLM_PROVIDER": "gemini"}, {"ANUMAAN_LLM_PROVIDER": "local-other"}])
def test_a_wrong_or_incomplete_setting_means_no_model_and_a_line_in_the_log(env, caplog):
    with caplog.at_level(logging.WARNING, logger="anumaan.copilot"):
        assert make_provider(env) is None
    assert "without a language model" in caplog.text


def test_the_key_is_never_logged(caplog, monkeypatch):
    from backend.agent import gemini_pool
    real = gemini_pool.GeminiPool
    monkeypatch.setattr(gemini_pool, "GeminiPool", lambda keys: real(keys, client=lambda key: object()))
    with caplog.at_level(logging.DEBUG):
        made = make_provider({"ANUMAAN_LLM_PROVIDER": "gemini", "GEMINI_API_KEY": "secret-one,secret-two"})
    assert isinstance(made, GeminiStream) and made.client.status() == {"total": 2, "ready": 2} and "secret" not in caplog.text


def test_a_test_never_talks_to_a_real_model():
    assert providers.provider() is None


def test_ollama_answers_are_streamed():
    class Reply:
        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

        def raise_for_status(self):
            return None

        def iter_lines(self):
            yield '{"message": {"content": "Oil "}}'
            yield '{"message": {"content": "is low.", "tool_calls": [{"function": {"name": "t", "arguments": {"a": 1}}}]}}'
            yield '{"done": true, "prompt_eval_count": 7, "eval_count": 3}'

    class Client:
        sent = None

        def stream(self, method, path, json):
            self.sent = json
            return Reply()
    client = Client()
    model = OllamaStream(client, "m", settings()["ollama"], settings()["answer"])
    parts = list(model.stream("be brief", [{"role": "user", "text": "hi"}], []))
    assert parts == [{"text": "Oil "}, {"tool_calls": [{"name": "t", "args": {"a": 1}}]}, {"text": "is low."}]
    assert client.sent["messages"][0] == {"role": "system", "content": "be brief"} and model.usage == {"in": 7, "out": 3}
