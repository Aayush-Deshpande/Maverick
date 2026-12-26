"""NASA ACES loader rules (needs the dataset; skipped without it)."""
import pytest

from backend.datasets.real.aces import STANDARD_NAME


def test_second_issues_of_an_hour_are_not_counted():
    assert STANDARD_NAME.match("M088002") and not STANDARD_NAME.match("M088002a")


def test_each_airborne_second_is_used_once():
    from backend.datasets.real import DatasetUnavailable
    from backend.datasets.real.aces import hours
    try:
        files = [h["file"] for h in hours()]
    except (DatasetUnavailable, FileNotFoundError) as e:
        pytest.skip(str(e))
    if not files:
        pytest.skip("ACES is not on this machine")
    assert len(files) == len({f.split(".")[0][:7] for f in files}) == 65


def _frame(t, egt):
    from backend.core.frame import Frame
    return Frame(t=float(t), source="REPLAY", engine_config_id="", cht=[90.0] * 4, egt=[egt] * 4)


def test_a_loss_of_combustion_is_not_counted_as_healthy_flight():
    from backend.datasets.real.aces import combustion_losses, is_healthy
    F = [_frame(t, 120.0 if 1000 <= t < 1300 or 1350 <= t < 1400 else 700.0) for t in range(3000)]
    losses = combustion_losses(F)
    assert losses == [(1000.0, 1399.0)]                       # a short flicker of heat does not split the event
    assert is_healthy(800, losses) and not is_healthy(900, losses) and not is_healthy(1900, losses) and is_healthy(2100, losses)


def test_one_hot_cylinder_means_the_engine_still_burns():
    from backend.datasets.real.aces import combustion_losses
    f = _frame(0, 100.0)
    f.egt[2] = 650.0
    assert combustion_losses([f]) == []
