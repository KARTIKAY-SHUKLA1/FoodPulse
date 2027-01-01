from pathlib import Path
import hashlib
import requests
import pandas as pd

URL = "https://data.mendeley.com/public-files/datasets/2h5v92w5hm/files/ef5b69ca-5a25-4a2e-9020-f75ecbfd9ed6/file_downloaded"
SHA = "981692120a4e7302d1c71f78378f08234ba125f8dc1bf0bfd1a7872b55a3ffdd"


def fetch():
    path = Path("data/raw/encalientes_data.xlsx")
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        data = path.read_bytes()
    else:
        response = requests.get(URL, timeout=60)
        response.raise_for_status()
        data = response.content
    if hashlib.sha256(data).hexdigest() != SHA:
        raise ValueError(
            "Source changed or corrupt. Inspect cached workbook and version."
        )
    if not path.exists():
        path.write_bytes(data)
    return path


def observed():
    a = pd.read_excel(fetch(), header=None)
    cols = a.iloc[1].astype(str).str.fullmatch(r"\d{4}-\d{2}")
    matrix = a.loc[2 : len(a) - 2, cols].astype(float)
    if not matrix.sum(axis=1).eq(a.iloc[2:-1, -1].astype(float)).all():
        raise ValueError("Customer totals disagree")
    matrix.index = a.iloc[2:-1, 0].astype(int)
    matrix.columns = pd.MultiIndex.from_arrays(
        [a.iloc[0].ffill()[cols].astype(int), a.iloc[1, cols.to_numpy()]],
        names=["restaurant", "month"],
    )
    result = (
        matrix.rename_axis("customer")
        .stack(["restaurant", "month"], future_stack=True)
        .dropna()
        .rename("orders")
        .reset_index()
    )
    if (
        result.duplicated(["customer", "restaurant", "month"]).any()
        or not ((result.orders > 0) & (result.orders % 1 == 0)).all()
        or result.orders.sum() != a.iloc[-1, -1]
    ):
        raise ValueError("Invalid order matrix")
    result.orders = result.orders.astype(int)
    return result
