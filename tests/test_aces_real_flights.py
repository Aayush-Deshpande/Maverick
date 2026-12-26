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
