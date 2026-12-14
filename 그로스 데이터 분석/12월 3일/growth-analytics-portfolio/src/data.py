"""실제 이커머스 거래 데이터(UCI Online Retail II)를 내려받아 정제한다.

- 출처: UCI Machine Learning Repository, Online Retail II (CC BY 4.0)
  영국 온라인 선물 쇼핑몰의 2009-12 ~ 2011-12 실제 거래 약 100만 건
- 정제 규칙
  1) 고객 ID 없는 거래 제거 (누가 샀는지 모르면 코호트·RFM 분석 불가)
  2) 취소 거래(송장번호가 'C'로 시작) 제거
  3) 수량·가격이 0 이하인 행 제거
"""
from __future__ import annotations

import io
import urllib.request
import zipfile

import pandas as pd

from common import DATA

URL = "https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip"
CLEAN = DATA / "online_retail_clean.csv.gz"


def clean(raw: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    df = raw.rename(columns={"Customer ID": "customer_id", "InvoiceDate": "invoice_date",
                             "Invoice": "invoice", "Quantity": "quantity", "Price": "price",
                             "Country": "country"})
    stats = {"raw_rows": len(df)}
    df = df.dropna(subset=["customer_id"])
    stats["no_customer_removed"] = stats["raw_rows"] - len(df)
    before = len(df)
    df = df[~df["invoice"].astype(str).str.startswith("C")]
    stats["cancel_removed"] = before - len(df)
    before = len(df)
    df = df[(df["quantity"] > 0) & (df["price"] > 0)]
    stats["invalid_removed"] = before - len(df)
    df = df.assign(
        customer_id=df["customer_id"].astype(int),
        invoice_date=pd.to_datetime(df["invoice_date"]),
        revenue=df["quantity"] * df["price"],
    )[["invoice", "customer_id", "invoice_date", "quantity", "price", "revenue", "country"]]
    stats["clean_rows"] = len(df)
    return df, stats


def load() -> tuple[pd.DataFrame, dict]:
    """정제본이 있으면 재사용(캐시), 없으면 내려받아 만든다."""
    DATA.mkdir(exist_ok=True)
    if CLEAN.exists():
        df = pd.read_csv(CLEAN, parse_dates=["invoice_date"])
        return df, {"clean_rows": len(df), "cached": True}
    print("원본 데이터 다운로드 중...")
    with urllib.request.urlopen(URL, timeout=120) as resp:
        blob = resp.read()
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        xlsx = next(n for n in z.namelist() if n.endswith(".xlsx"))
        sheets = pd.read_excel(io.BytesIO(z.read(xlsx)), sheet_name=None,
                               dtype={"Invoice": str, "StockCode": str})
    raw = pd.concat(sheets.values(), ignore_index=True)
    df, stats = clean(raw)
    df.to_csv(CLEAN, index=False, compression="gzip")
    return df, stats
