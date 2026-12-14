"""Bank customer churn EDA - pandas version of the dashboard calculations.

Run from the repository root:
    python analysis/churn_eda.py

Note: written to mirror the dashboard logic; it was not executed in the
environment where this repository was created (no Python there).
"""
from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "churn_train.csv"


def load() -> pd.DataFrame:
    df = pd.read_csv(DATA)
    for c in ["Age", "Tenure", "NumOfProducts", "HasCrCard", "IsActiveMember", "Exited"]:
        df[c] = df[c].round().astype(int)
    df["age_band"] = pd.cut(df["Age"], [0, 29, 39, 49, 59, 200],
                            labels=["~29", "30s", "40s", "50s", "60+"])
    df["products"] = df["NumOfProducts"].clip(upper=3).map({1: "1", 2: "2", 3: "3+"})
    df["active"] = df["IsActiveMember"].map({0: "inactive", 1: "active"})
    df["balance_group"] = np.where(df["Balance"] == 0, "zero", "positive")
    return df


def churn_table(df: pd.DataFrame, by) -> pd.DataFrame:
    """Customers, churners and churn rate (%) for each group."""
    t = df.groupby(by, observed=True)["Exited"].agg(customers="size", exited="sum")
    t["rate_pct"] = (100 * t["exited"] / t["customers"]).round(1)
    return t


def information_value(df: pd.DataFrame, col: str) -> float:
    """IV of a binned/categorical column against Exited (0.5 smoothing for empty cells)."""
    t = df.groupby(col, observed=True)["Exited"].agg(n="size", e="sum")
    s = t["n"] - t["e"]
    pe = t["e"].clip(lower=0.5) / t["e"].sum()
    ps = s.clip(lower=0.5) / s.sum()
    return float(((ps - pe) * np.log(ps / pe)).sum())


def main() -> None:
    df = load()
    n, e = len(df), int(df["Exited"].sum())
    print(f"Customers {n:,} | churned {e:,} | churn rate {100 * e / n:.1f}%\n")

    print("== Information Value (age in 10-year bands) ==")
    for col in ["NumOfProducts", "age_band", "Geography", "IsActiveMember", "Gender"]:
        print(f"{col:15s} {information_value(df, col):.3f}")

    combos = {
        "Gender x Age": ["Gender", "age_band"],
        "Geography x Gender": ["Geography", "Gender"],
        "Active x Age": ["active", "age_band"],
        "Active x Products": ["active", "products"],
        "Balance x Products (Simpson's paradox)": ["balance_group", "products"],
        "Geography x Gender x Active": ["Geography", "Gender", "active"],
    }
    for name, cols in combos.items():
        print(f"\n== {name} ==")
        print(churn_table(df, cols).to_string())

    print("\n== Balance alone ==")
    print(churn_table(df, "balance_group").to_string())


if __name__ == "__main__":
    main()
