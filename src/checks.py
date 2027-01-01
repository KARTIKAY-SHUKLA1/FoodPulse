import numpy as np
import openpyxl
from .excel import FILE


def reconcile(frames, q):
    o, s, c = (frames[k] for k in ("orders", "sessions", "campaigns"))
    done = o[o.status == "completed"]
    n = len(done)
    spend = c.spend.sum()
    buyers = s.loc[s.purchase == 1, "buyer"].nunique()
    gross = done.amount.sum()
    net = gross - done.discount.sum()
    expected = [
        len(o),
        n,
        gross,
        gross / n,
        n / len(o),
        1 - n / len(o),
        n / len(s),
        1 - n / (s.depth >= 3).sum(),
        1 - n / (s.depth >= 4).sum(),
        spend,
        spend / buyers,
        net / spend,
    ]
    a = q["Summary"].iloc[0]
    b = q["Abandonment"].iloc[0]
    m = q["Ads_campaign"].sum(numeric_only=True)
    sql = [
        a.placed,
        a.completed,
        a.gross,
        a.aov,
        a.completed / a.placed,
        a.cancellation,
        b.overall,
        b.cart,
        b.checkout,
        m.spend,
        m.spend / m.acquired,
        m.attributed / m.spend,
    ]
    with open(FILE, "rb") as file:
        w = openpyxl.load_workbook(file, data_only=True)
    x = [cell.value for row in (5, 9) for cell in w["Overview"][row][1:7]]
    np.testing.assert_allclose(sql, expected, rtol=1e-7)
    np.testing.assert_allclose(x, expected, rtol=1e-7)
    np.testing.assert_allclose(
        q["Funnel"].reached, [(s.depth >= i).sum() for i in range(1, 6)]
    )
    np.testing.assert_allclose(
        [a.mean_minutes, a.delay_rate, q["Median"].median_minutes[0]],
        [done.minutes.mean(), (done.minutes > 45).mean(), done.minutes.median()],
    )
    np.testing.assert_equal(q["RealTrend"].volume.sum(), 18991)
    if len(q) != 27 or any(d.empty for d in q.values()):
        raise ValueError("Expected 27 populated result sets")
