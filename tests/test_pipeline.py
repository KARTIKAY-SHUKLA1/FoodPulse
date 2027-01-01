import pandas as pd
import pytest
from src.model import simulate, clean, validate
from src.source import observed
from src.database import load, queries
from src.checks import reconcile


@pytest.fixture(scope="module")
def data():
    return {"observed": observed(), **simulate()}


def test_source(data):
    d = data["observed"]
    assert (d.customer.nunique(), d.restaurant.nunique(), d.orders.sum()) == (
        100,
        642,
        18991,
    )


@pytest.mark.parametrize(
    "fault", ["duplicate", "negative", "missing", "unknown", "backwards"]
)
def test_reject(data, fault):
    d = data["orders"].dropna().head(2).copy()
    col, value = {
        "duplicate": ("sid", d.sid.iloc[-1]),
        "negative": ("discount", -1),
        "missing": ("delivered", pd.NaT),
        "unknown": ("status", "other"),
        "backwards": ("delivered", d.placed.iloc[0] - pd.Timedelta(minutes=1)),
    }[fault]
    d.loc[d.index[0], col] = value
    with pytest.raises(ValueError):
        clean(d)


def test_order_math(data):
    d = data["orders"].dropna().head(2).copy()
    d["status"] = [" Completed ", "Canceled"]
    d["amount"] = [100, 500]
    d["discount"] = [10, 50]
    d["delivered"] = [d.placed.iloc[0] + pd.Timedelta(minutes=45), pd.NaT]
    x = clean(d)
    assert x.net.tolist() == [90, 0] and x.gross.sum() / x.minutes.count() == 100
    assert (
        x.minutes.mean() == 45
        and x.late.sum() == 0
        and x.status.eq("cancelled").mean() == 0.5
    )


def test_sequence(data):
    e = data["events"].copy()
    e.loc[e.step == 2, "stamp"] -= pd.Timedelta(minutes=2)
    with pytest.raises(ValueError):
        validate(data["sessions"], e, data["orders"])


def test_delivery_event(data):
    e = data["events"].query("step==5").set_index("sid")
    assert e.stamp.equals(data["orders"].dropna().set_index("sid").delivered)


def test_acquisition(data):
    s = data["sessions"]
    assert s.groupby("buyer").acquired.sum().equals(s.groupby("buyer").purchase.max())
    assert data["campaigns"].clicks.sum() == len(s)


def test_repeat_load_and_reporting(data, tmp_path, monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "sqlite:///" + (tmp_path / "test.db").as_posix())
    load(data).dispose()
    db = load(data)
    q = queries(db, export=False)
    reconcile(data, q)
    ads = q["Ads_channel"].set_index("channel")
    for channel, g in data["campaigns"].groupby("channel"):
        row = ads.loc[channel]
        assert row.ctr == pytest.approx(g.clicks.sum() / g.impressions.sum())
        assert row.cpo == pytest.approx(g.spend.sum() / row.completed)
        assert row.cac == pytest.approx(g.spend.sum() / row.acquired)
        assert row.roas == pytest.approx(row.attributed / g.spend.sum())
    db.dispose()

