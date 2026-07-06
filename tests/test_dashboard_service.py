from app.services.dashboard_service import _pct_change


def test_pct_change_increase() -> None:
    assert _pct_change(120, 100) == 20.0


def test_pct_change_decrease() -> None:
    assert _pct_change(50, 100) == -50.0


def test_pct_change_zero_previous_returns_none() -> None:
    assert _pct_change(10, 0) is None


def test_pct_change_zero_both() -> None:
    assert _pct_change(0, 0) is None
