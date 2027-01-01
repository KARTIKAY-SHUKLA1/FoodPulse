import pandas as pd
import numpy as np

STAGES = ["Search", "Menu", "Cart", "Checkout", "Completed"]


def clean(o):
    o = o.copy()
    o["status"] = o.status.str.strip().str.lower().replace({"canceled": "cancelled"})
    for col in ["placed", "delivered"]:
        o[col] = pd.to_datetime(o[col])
    o["minutes"] = (o.delivered - o.placed).dt.total_seconds() / 60
    done = o.status.eq("completed")
    if (
        o.sid.duplicated().any()
        or o.drop(columns=["minutes", "delivered"]).isna().any().any()
        or not o.status.isin(["completed", "cancelled"]).all()
        or not done.equals(o.delivered.notna())
        or (o.minutes.dropna() <= 0).any()
        or (o.amount <= 0).any()
        or not o.discount.between(0, o.amount).all()
    ):
        raise ValueError("Invalid orders")
    o["gross"] = o.amount.where(done, 0)
    o["discount"] = o.discount.where(done, 0)
    o["net"] = o.gross - o.discount
    o["late"] = (o.minutes > 45).where(done).astype("Int64")
    o["hour_of_day"] = o.placed.dt.hour
    return o


def validate(s, e, o):
    g = e.sort_values(["sid", "stamp"]).groupby("sid")
    if (
        e.isna().any().any()
        or e.duplicated(["sid", "stamp"]).any()
        or not g.cumcount().add(1).eq(e.loc[g.cumcount().index, "step"]).all()
        or not g.size().equals(s.set_index("sid").depth.sort_index())
        or not set(s.loc[s.depth == 5, "sid"])
        == set(o.loc[o.status == "completed", "sid"])
        or not set(o.sid) <= set(s.loc[s.depth >= 4, "sid"])
    ):
        raise ValueError("Invalid event sequence")


def simulate(seed=4141, n=24000):
    r = np.random.default_rng(seed)
    t = (
        pd.Timestamp("2025-01-01")
        + pd.to_timedelta(r.integers(90, size=n), unit="D")
        + pd.to_timedelta(
            r.choice(
                [10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21],
                n,
                p=np.array([2, 4, 12, 16, 8, 3, 3, 5, 9, 15, 15, 8]) / 100,
            )
            * 3600
            + r.integers(3600, size=n),
            unit="s",
        )
    )
    t = t.sort_values()
    channel = r.choice(["Social", "Paid Search", "Affiliate"], n, p=[0.45, 0.35, 0.2])
    s = pd.DataFrame(
        dict(
            sid=np.arange(1, n + 1),
            buyer=r.integers(1, 7501, n),
            started=t,
            day=t.strftime("%Y-%m-%d"),
            month=t.strftime("%Y-%m"),
            channel=channel,
        )
    )
    s["campaign"] = s.month + " " + s.channel
    u = r.random((4, n))
    reach = np.cumprod(
        [
            u[0] < 0.86,
            u[1]
            < np.select(
                [channel == "Social", channel == "Paid Search"], [0.46, 0.64], 0.56
            ),
            u[2] < 0.76,
            u[3] < 0.82,
        ],
        axis=0,
    )
    placed = reach[-1].astype(bool)
    zone = r.choice(["East", "Central", "West"], n)
    rid = r.integers(1, 31, n)
    peak = np.isin(t.hour, [13, 19, 20])
    cancel = r.random(n) < (0.04 + 0.04 * peak + 0.05 * (rid <= 4))
    s["depth"] = 1 + reach[:3].sum(axis=0) + (placed & ~cancel)
    s["purchase"] = (s.depth == 5).astype(int)
    s["segment"] = np.where(
        s.groupby("buyer").purchase.cumsum() > s.purchase, "Returning", "New"
    )
    s["acquired"] = s.purchase * s.segment.eq("New")
    events = pd.concat(
        [
            pd.DataFrame(
                dict(
                    sid=s.sid, step=i, stage=name, stamp=t + pd.Timedelta(minutes=i - 1)
                )
            )[s.depth >= i]
            for i, name in enumerate(STAGES, 1)
        ],
        ignore_index=True,
    )
    duration = np.maximum(
        8,
        np.rint(r.normal(29, 8, n) + 9 * peak + 6 * (zone == "West") + 8 * (rid <= 4)),
    )
    start = t + pd.Timedelta(minutes=3)
    raw = pd.DataFrame(
        dict(
            sid=s.sid,
            placed=start,
            delivered=(start + pd.to_timedelta(duration, unit="m")).where(~cancel),
            status=np.where(cancel, "Canceled", "Completed"),
            zone=zone,
            rid=rid,
            amount=r.integers(180, 901, n),
            discount=r.choice([0, 40, 80], n, p=[0.6, 0.3, 0.1]),
        )
    )[placed]
    orders = clean(raw)
    final = events.step.eq(5)
    events.loc[final, "stamp"] = events.loc[final, "sid"].map(
        orders.set_index("sid").delivered
    )
    validate(s, events, orders)
    c = s.groupby(["campaign", "month", "channel"]).size().reset_index(name="clicks")
    c["impressions"] = (
        (
            c.clicks
            / c.channel.map({"Social": 0.018, "Paid Search": 0.054, "Affiliate": 0.032})
        )
        .round()
        .astype(int)
    )
    c["spend"] = c.clicks * c.channel.map(
        {"Social": 9, "Paid Search": 15, "Affiliate": 10}
    )
    return {"campaigns": c, "sessions": s, "events": events, "orders": orders}
