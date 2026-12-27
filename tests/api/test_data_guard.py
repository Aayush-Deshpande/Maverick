"""D117: the server stops serving before the free outbound data of the month is used up."""
import asyncio
import json

import pytest
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

import backend.server.data_guard as data_guard
from backend.server.data_guard import GB, DataGuard, bytes_sent
from backend.server.main import app


class Net:
    def __init__(self):
        self.sent, self.month = 0, "2026-12"

    def guard(self, tmp_path, limit_gb=1.0):
        return DataGuard(limit_gb, tmp_path / "d.json", counter=lambda: self.sent, month=lambda: self.month)


def test_it_counts_and_stops_at_the_limit(tmp_path):
    net = Net()
    g = net.guard(tmp_path)
    net.sent = int(0.6 * GB)
    g.check()
    assert not g.used_up and g.summary() == {"month": "2026-12", "sent_gb": 0.6, "limit_gb": 1.0}
    net.sent = int(1.0 * GB)
    g.check()
    assert g.used_up


def test_a_restart_remembers_the_month(tmp_path):
    net = Net()
    g = net.guard(tmp_path)
    net.sent = int(0.7 * GB)
    g.check()
    net.sent = int(0.1 * GB)                            # new container: its counter began at zero
    assert net.guard(tmp_path).sent == pytest.approx(0.8 * GB)


def test_a_new_month_starts_at_zero_without_a_restart(tmp_path):
    net = Net()
    g = net.guard(tmp_path)
    net.sent = int(2 * GB)
    g.check()
    assert g.used_up
    net.month = "2027-01"
    g.check()
    assert not g.used_up


def test_an_unreadable_total_counts_as_used_up(tmp_path):
    (tmp_path / "d.json").write_text("{broken", encoding="utf-8")
    assert Net().guard(tmp_path).used_up
    (tmp_path / "d.json").write_text(json.dumps({"month": "2026-12"}), encoding="utf-8")
    assert Net().guard(tmp_path).used_up


def test_the_operating_system_counter_leaves_out_loopback(tmp_path, monkeypatch):
    f = tmp_path / "dev"
    f.write_text("Inter-|   Receive  |  Transmit\n face |bytes ...|bytes ...\n"
                 "    lo:  500 1 0 0 0 0 0 0  999 1 0 0 0 0 0 0\n"
                 "  eth0: 7000 9 0 0 0 0 0 0 1234 8 0 0 0 0 0 0\n", encoding="ascii")
    monkeypatch.setattr(data_guard, "COUNTERS", f)
    assert bytes_sent() == 1234


def test_past_the_limit_nothing_is_served_except_the_local_health_check(tmp_path, monkeypatch):
    net = Net()
    g = net.guard(tmp_path)
    monkeypatch.setattr(data_guard, "GUARD", g)
    with TestClient(app) as c:
        assert c.get("/").status_code == 200
        net.sent = int(3 * GB)
        g.check()
        for path in ("/", "/health", "/api/v1/engines"):
            r = c.get(path, headers={"Origin": "http://localhost:5173"})
            assert r.status_code == 503 and r.json()["detail"]["code"] == "DATA_LIMIT", path
            assert r.headers["access-control-allow-origin"]         # the web app can read why
        with pytest.raises(WebSocketDisconnect), c.websocket_connect("/ws/v1"):
            pass
    # Docker's own check comes from inside the container: it never leaves the machine and must still see a living server
    reached = []

    async def inner(scope, receive, send):
        reached.append(scope["client"][0])
    asyncio.run(data_guard.DataGuardMiddleware(inner)({"type": "http", "client": ("127.0.0.1", 5000)}, None, None))
    assert reached == ["127.0.0.1"]


def test_no_limit_configured_means_no_guard(monkeypatch):
    monkeypatch.setattr(data_guard, "GUARD", None)
    monkeypatch.delenv(data_guard.LIMIT_ENV, raising=False)
    data_guard.start_guard()
    assert data_guard.GUARD is None and not data_guard.used_up()
