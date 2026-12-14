"""Export aggregated metrics for the HTML dashboard.

Usage: python dash_data.py <source.xlsx> <out.json>
"""
import json
import sys

import pandas as pd

import eda_analysis

PERIODS = {
    "all": ("전체", "2009-12", "2011-12"),
    "fy1": ("FY1 (09.12–10.11)", "2009-12", "2010-11"),
    "fy2": ("FY2 (10.12–11.11)", "2010-12", "2011-11"),
}


def period_slice(df: pd.DataFrame, start: str, end: str) -> pd.DataFrame:
    m = df["InvoiceDate"].dt.to_period("M").astype(str)
    return df[(m >= start) & (m <= end)]


def period_metrics(sales, nodup, first_buy, start, end) -> dict:
    s = period_slice(sales, start, end)
    n = period_slice(nodup, start, end)
    cs = s.dropna(subset=["Customer ID"])
    orders_per = cs.groupby("Customer ID")["Invoice"].nunique()
    custs = orders_per.index
    fb = first_buy.loc[custs].dt.to_period("M").astype(str)
    rev = float(s["Revenue"].sum())
    orders = int(s["Invoice"].nunique())
    ct = (s.groupby("Country").agg(rev=("Revenue", "sum"), orders=("Invoice", "nunique"),
                                   cust=("Customer ID", "nunique"))
          .sort_values("rev", ascending=False))
    pr = (s.groupby("StockCode").agg(name=("Description", lambda x: x.mode().iloc[0]),
                                     rev=("Revenue", "sum"), qty=("Quantity", "sum"),
                                     orders=("Invoice", "nunique"))
          .sort_values("rev", ascending=False).head(8))
    return {
        "revenue": rev, "orders": orders, "aov": rev / orders,
        "customers": int(len(custs)),
        "newCustomers": int(((fb >= start) & (fb <= end)).sum()),
        "repeatRate": float((orders_per >= 2).mean()),
        "cancelRate": float(n.loc[n["Invoice"].str.startswith("C"), "Invoice"].nunique()
                            / n["Invoice"].nunique()),
        "countries": [{"name": k, "rev": float(v.rev), "orders": int(v.orders),
                       "cust": int(v.cust)} for k, v in ct.head(8).iterrows()],
        "countryOther": float(ct["rev"].iloc[8:].sum()),
        "products": [{"code": k, "name": v["name"], "rev": float(v.rev), "qty": int(v.qty),
                      "orders": int(v.orders)} for k, v in pr.iterrows()],
    }


SEG_ORDER = ["챔피언", "충성 고객", "신규·최근 고객", "관심 필요", "이탈 위험", "휴면"]


def rfm_block(rfm: pd.DataFrame, snapshot: pd.Timestamp) -> dict:
    """Segment summary and 5x5 R x F grid for one RFM snapshot."""
    seg = rfm.groupby("세그먼트").agg(n=("R", "size"), rev=("M", "sum"), r=("R", "mean"),
                                    f=("F", "mean"), m=("M", "mean"),
                                    mMed=("M", "median")).reindex(SEG_ORDER)
    grid = rfm.groupby(["R_score", "F_score"]).agg(n=("M", "size"), rev=("M", "sum"),
                                                   m=("M", "mean"))
    cells = [[{"n": int(grid.loc[(r, f), "n"]) if (r, f) in grid.index else 0,
               "rev": float(grid.loc[(r, f), "rev"]) if (r, f) in grid.index else 0.0,
               "m": float(grid.loc[(r, f), "m"]) if (r, f) in grid.index else 0.0}
              for f in range(1, 6)] for r in range(1, 6)]
    return {
        "snapshot": f"{snapshot:%Y-%m-%d}",
        "n": int(len(rfm)), "rev": float(rfm["M"].sum()),
        "segments": [{"name": k, "n": int(v.n), "rev": float(v.rev), "r": float(v.r),
                      "f": float(v.f), "m": float(v.m), "mMed": float(v.mMed)}
                     for k, v in seg.fillna(0).iterrows()],
        "grid": cells,
    }


def rfm_by_period(sales: pd.DataFrame) -> tuple[dict, dict]:
    """RFM per analysis period, plus FY1 -> FY2 segment migration."""
    out, frames = {}, {}
    for key, (_, start, end) in PERIODS.items():
        rfm, _, _, _, snap = eda_analysis.customers(period_slice(sales, start, end))
        frames[key] = rfm
        out[key] = rfm_block(rfm, snap)
    a, b = frames["fy1"]["세그먼트"], frames["fy2"]["세그먼트"]
    to = b.reindex(a.index).fillna("FY2 미구매")
    mig = pd.crosstab(a, to).reindex(index=SEG_ORDER, columns=SEG_ORDER + ["FY2 미구매"],
                                     fill_value=0)
    migration = {"from": SEG_ORDER, "to": list(mig.columns),
                 "counts": mig.astype(int).values.tolist(),
                 "newInFy2": int((~b.index.isin(a.index)).sum())}
    return out, migration


def main(src: str, out: str) -> None:
    raw = eda_analysis.load(src)
    nodup, sales, _, _ = eda_analysis.clean(raw)
    cs = sales.dropna(subset=["Customer ID"])
    first_buy = cs.groupby("Customer ID")["InvoiceDate"].min()
    first_month = first_buy.dt.to_period("M")

    mo = eda_analysis.monthly(sales)
    act = cs[["Customer ID", "Month"]].drop_duplicates()
    act = act.assign(new=act["Month"] == act["Customer ID"].map(first_month))
    nr = act.groupby("Month")["new"].agg(["sum", "size"])
    mo["new"] = nr["sum"].values
    mo["returning"] = (nr["size"] - nr["sum"]).values

    coh = eda_analysis.cohorts(sales)
    coh = coh.iloc[:13, :13]
    ret = (coh.div(coh[0], axis=0)).round(4)

    rfm, seg, *_ = eda_analysis.customers(sales)
    f = rfm["F"]
    funnel = [{"label": lab, "n": int((f >= k).sum())}
              for lab, k in [("1회 이상 구매", 1), ("2회+", 2), ("3회+", 3), ("5회+", 5),
                             ("10회+", 10)]]
    rfm_periods, migration = rfm_by_period(sales)
    data = {
        "asOf": f"{raw['InvoiceDate'].max():%Y-%m-%d}",
        "periods": {k: {"label": lab, "start": a, "end": b,
                        **period_metrics(sales, nodup, first_buy, a, b)}
                    for k, (lab, a, b) in PERIODS.items()},
        "monthly": [{"m": r["월"], "rev": float(r["매출"]), "orders": int(r["주문수"]),
                     "cust": int(r["고객수"]), "new": int(r["new"]),
                     "ret": int(r["returning"])} for _, r in mo.iterrows()],
        "cohort": {"rows": list(coh.index), "size": [int(x) for x in coh[0]],
                   "ret": [[None if pd.isna(x) else float(x) for x in row]
                           for row in ret.values]},
        "segments": [{"name": r["세그먼트"], "n": int(r["고객수"]), "rev": float(r["총매출"]),
                      "r": float(r["평균_최근성_일"]), "f": float(r["평균_구매횟수"]),
                      "m": float(r["평균_구매액"])} for _, r in seg.iterrows()],
        "funnel": funnel,
        "rfm": rfm_periods,
        "migration": migration,
        "totals": {"rawRows": len(raw), "cleanRows": len(sales),
                   "customers": int(len(rfm))},
    }
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False)
    print("saved", out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
