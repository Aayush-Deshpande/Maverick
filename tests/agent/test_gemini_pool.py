"""Gemini key fallback: which key is asked, how long a failed one rests, and what the operator is told."""
import datetime as dt
from types import SimpleNamespace

import pytest

from backend.agent import gemini_pool as gp
from backend.agent.gemini_pool import GeminiPool, GeminiUnavailable, parse_keys

NOW = dt.datetime(2026, 12, 27, 7, 0, tzinfo=dt.timezone.utc).timestamp()          # 23:00 on 26 Dec in California


class ApiError(Exception):
    def __init__(self, code, **detail):
        super().__init__(f"{code} secret-key-text")
        self.code, self.status, self.details = code, "X", {"error": {"details": [detail]}}


DAILY = ApiError(429, violations=[{"quotaId": "GenerateRequestsPerDayPerProjectPerModel-FreeTier"}])
MINUTE = ApiError(429, violations=[{"quotaId": "GenerateRequestsPerMinutePerProjectPerModel-FreeTier"}], retryDelay="37s")


@pytest.fixture
def rig():
    """A pool over fake keys: `fail[key]` is raised instead of answering, `asked` records the calls."""
    r = SimpleNamespace(now=NOW, fail={}, asked=[])

    def client(key):
        def generate_content(**_):
            r.asked.append(key)
            if key in r.fail:
                raise r.fail[key]
            return f"answer from {key}"

        def generate_content_stream(**_):
            yield generate_content()
            yield "more"
        return SimpleNamespace(models=SimpleNamespace(generate_content=generate_content,
                                                      generate_content_stream=generate_content_stream))
    r.pool = GeminiPool(["a", "b", "c"], client=client, clock=lambda: r.now)
    r.ask = lambda: r.pool.models.generate_content(model="m", contents=[])
    return r


def test_keys_are_split_cleaned_and_deduplicated():
    assert parse_keys(' "k1", k2;k3\nk1,, ') == ["k1", "k2", "k3"]
    assert parse_keys("") == []


def test_stays_on_one_key_while_it_works(rig):
    assert [rig.ask() for _ in range(3)] == ["answer from a"] * 3


def test_daily_quota_moves_on_and_returns_after_midnight_pacific(rig):
    rig.fail["a"] = DAILY
    assert rig.ask() == "answer from b" and rig.ask() == "answer from b"
    assert rig.asked == ["a", "b", "b"]                                            # the spent key is not asked again
    assert rig.pool.status() == {"total": 3, "ready": 2}
    rig.now += 3601                                                                # past midnight in California
    assert rig.pool.status()["ready"] == 3


def test_minute_limit_rests_as_long_as_google_asks(rig):
    rig.fail["a"] = MINUTE
    rig.ask()
    rig.now += 36
    assert rig.pool.status()["ready"] == 2
    rig.now += 2
    assert rig.pool.status()["ready"] == 3


@pytest.mark.parametrize("bad", [ApiError(401), ApiError(403), ApiError(400, reason="API_KEY_INVALID")])
def test_rejected_key_is_skipped(rig, bad):
    rig.fail["a"] = bad
    assert rig.ask() == "answer from b"


@pytest.mark.parametrize("bad", [ApiError(503), ApiError(500), TimeoutError()])
def test_outage_or_timeout_tries_the_next_key(rig, bad):
    rig.fail["a"] = bad
    assert rig.ask() == "answer from b"


def test_a_wrong_request_does_not_burn_the_other_keys(rig):
    rig.fail["a"] = ApiError(400, reason="INVALID_ARGUMENT")
    with pytest.raises(GeminiUnavailable):
        rig.ask()
    assert rig.asked == ["a"] and rig.pool.status()["ready"] == 3


def test_all_spent_says_when_it_returns_and_stops_calling(rig):
    rig.fail = {"a": DAILY, "b": DAILY, "c": MINUTE}
    with pytest.raises(GeminiUnavailable) as e:
        rig.ask()
    assert e.value.notice["code"] == "quota" and e.value.notice["retry_at"] == pytest.approx(NOW + 37)
    assert "secret-key-text" not in str(e.value) + e.value.notice["text"]
    n = len(rig.asked)
    with pytest.raises(GeminiUnavailable):
        rig.ask()
    assert len(rig.asked) == n                                                     # no network while all rest


def test_slow_failures_stop_at_the_deadline(rig):
    def slow(**_):
        rig.now += gp.CALL_TIMEOUT_S
        rig.asked.append("slow")
        raise TimeoutError
    for c in rig.pool._clients:
        c.models.generate_content = slow
    with pytest.raises(GeminiUnavailable) as e:
        rig.ask()
    assert len(rig.asked) == 2 and e.value.notice["code"] == "unavailable"


def test_stream_moves_on_before_the_first_text(rig):
    rig.fail["a"] = DAILY
    assert list(rig.pool.models.generate_content_stream(model="m")) == ["answer from b", "more"]


def test_the_real_client_asks_the_api_version_that_has_our_model():
    genai = pytest.importorskip("google.genai")
    assert genai.__version__
    client = gp._google_client("not-a-real-key")
    assert client._api_client._http_options.api_version == "v1beta"
