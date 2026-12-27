"""The language model behind the copilot: Gemini, a local Ollama model, or none (D31), streamed.

Settings: configs/llm.json, overridden by the environment (.env locally):
  ANUMAAN_LLM_PROVIDER  none (default) | gemini | qwen | local-other
  ANUMAAN_LLM_MODEL_ID  another model of that provider
  GEMINI_API_KEY        one key, or several separated by commas (gemini_pool.py). Never logged.
  OLLAMA_HOST           address of the local Ollama server
APIs: https://ai.google.dev/gemini-api/docs/function-calling (google-genai 3.9.0), https://docs.ollama.com/api/chat.
"""
from __future__ import annotations

import json
import logging
import os
import threading
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional

logger = logging.getLogger("anumaan.copilot")
ROOT = Path(__file__).resolve().parents[2]
LOCAL_TIMEOUT_S = 180.0            # a local model may first have to be loaded


def settings() -> Dict[str, Any]:
    return json.loads((ROOT / "configs" / "llm.json").read_text(encoding="utf-8"))


class Provider:
    """stream(system, turns, tools) yields {"text": str} pieces and {"tool_calls": [{"name", "args"}]}."""
    name = "none"
    model = ""
    usage: Optional[Dict[str, Any]] = None          # tokens of the last call

    def stream(self, system: str, turns: List[Dict[str, str]], tools: List[Dict[str, Any]]) -> Iterator[Dict[str, Any]]:
        raise NotImplementedError


class GeminiStream(Provider):
    name = "gemini"

    def __init__(self, client: Any, model: str, answer: Dict[str, Any]) -> None:
        self.client, self.model, self.answer = client, model, answer

    def stream(self, system: str, turns: List[Dict[str, str]], tools: List[Dict[str, Any]]) -> Iterator[Dict[str, Any]]:
        from google.genai import types
        contents = [types.Content(role="user" if t["role"] == "user" else "model", parts=[types.Part(text=t["text"])]) for t in turns]
        declared = [types.Tool(function_declarations=[types.FunctionDeclaration(
            name=t["name"], description=t["description"], parameters_json_schema=t["parameters"]) for t in tools])] if tools else None
        config = types.GenerateContentConfig(
            system_instruction=system, temperature=self.answer["temperature"], max_output_tokens=self.answer["max_tokens"], tools=declared,
            automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True))
        for chunk in self.client.models.generate_content_stream(model=self.model, contents=contents, config=config):
            for c in (chunk.candidates or [])[:1]:
                for part in (c.content.parts if c.content else None) or []:
                    if part.function_call:
                        yield {"tool_calls": [{"name": part.function_call.name, "args": dict(part.function_call.args or {})}]}
                    elif part.text and not getattr(part, "thought", False):
                        yield {"text": part.text}
            used = getattr(chunk, "usage_metadata", None)
            if used is not None:
                self.usage = {"in": used.prompt_token_count or 0, "out": used.candidates_token_count or 0}


class OllamaStream(Provider):
    name = "ollama"

    def __init__(self, client: Any, model: str, local: Dict[str, Any], answer: Dict[str, Any]) -> None:
        self.client, self.model, self.local, self.answer = client, model, local, answer

    def stream(self, system: str, turns: List[Dict[str, str]], tools: List[Dict[str, Any]]) -> Iterator[Dict[str, Any]]:
        body = {"model": self.model, "stream": True, "think": False, "keep_alive": self.local["keep_alive"],
                "options": {"num_ctx": self.local["num_ctx"], "temperature": self.answer["temperature"], "num_predict": self.answer["max_tokens"]},
                "messages": [{"role": "system", "content": system}] + [{"role": t["role"], "content": t["text"]} for t in turns],
                "tools": [{"type": "function", "function": t} for t in tools]}
        with self.client.stream("POST", "/api/chat", json=body) as resp:
            resp.raise_for_status()
            for line in resp.iter_lines():
                data = json.loads(line) if line else {}
                if data.get("error"):
                    raise RuntimeError(data["error"])
                msg = data.get("message") or {}
                if msg.get("tool_calls"):
                    yield {"tool_calls": [{"name": c["function"]["name"], "args": c["function"].get("arguments") or {}} for c in msg["tool_calls"]]}
                if msg.get("content"):
                    yield {"text": msg["content"]}
                if data.get("done"):
                    self.usage = {"in": data.get("prompt_eval_count") or 0, "out": data.get("eval_count") or 0}


def make_provider(env: Dict[str, str]) -> Optional[Provider]:
    cfg = settings()
    name = env.get("ANUMAAN_LLM_PROVIDER", cfg["default_provider"]).lower()
    if name not in cfg["providers"]:
        logger.warning("unknown ANUMAAN_LLM_PROVIDER=%r: answering without a language model. Valid: %s", name, sorted(cfg["providers"]))
        return None
    chosen = cfg["providers"][name]
    model = env.get("ANUMAAN_LLM_MODEL_ID") or chosen["model"]
    if name == "none":
        return None
    if not model:
        logger.error("ANUMAAN_LLM_PROVIDER=%s needs ANUMAAN_LLM_MODEL_ID: answering without a language model", name)
        return None
    if chosen["runtime"] == "ollama":
        import httpx
        client = httpx.Client(base_url=env.get("OLLAMA_HOST", "http://localhost:11434"), timeout=LOCAL_TIMEOUT_S)
        return OllamaStream(client, model, cfg["ollama"], cfg["answer"])
    from backend.agent.gemini_pool import GeminiPool, parse_keys
    keys = parse_keys(env.get("GEMINI_API_KEY", ""))
    if not keys:
        logger.error("ANUMAAN_LLM_PROVIDER=gemini needs GEMINI_API_KEY: answering without a language model")
        return None
    return GeminiStream(GeminiPool(keys), model, cfg["answer"])


_provider: Optional[Provider] = None
_made = False
_lock = threading.Lock()


def provider() -> Optional[Provider]:
    """The configured model, made once. Never a real one under pytest: a test must not depend on the network."""
    global _provider, _made
    if "PYTEST_CURRENT_TEST" in os.environ:
        return None
    with _lock:
        if not _made:
            from dotenv import load_dotenv
            load_dotenv(ROOT / ".env")
            _provider, _made = make_provider(dict(os.environ)), True
    return _provider
