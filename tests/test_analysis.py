"""분석 지표가 맞게 계산되는지 작은 가짜 데이터로 검증한다 (인터넷 불필요)."""
import math

import numpy as np
import pandas as pd
import pytest

import abtest
import cohort
import data
import funnel
import rfm


def tx(rows):
    """(고객, 'YYYY-MM-DD', 금액, 송장) 리스트 → 거래 DataFrame"""
    return pd.DataFrame([{"customer_id": c, "invoice_date": pd.Timestamp(d), "revenue": r, "invoice": inv}
                         for c, d, r, inv in rows])


# ---------- 정제 ----------
def test_clean_removes_bad_rows():
    raw = pd.DataFrame({
        "Invoice": ["1", "C2", "3", "4"], "Customer ID": [10.0, 10.0, None, 11.0],
        "InvoiceDate": ["2010-01-01"] * 4, "Quantity": [2, 1, 1, -1], "Price": [5.0, 5.0, 5.0, 5.0],
        "Country": ["UK"] * 4,
    })
    df, stats = data.clean(raw)
    assert len(df) == 1 and df["revenue"].item() == 10.0
    assert stats["cancel_removed"] == 1 and stats["no_customer_removed"] == 1 and stats["invalid_removed"] == 1


# ---------- 코호트 ----------
def test_retention_matrix():
    df = tx([
        (1, "2010-01-05", 1, "a"), (1, "2010-02-05", 1, "b"),   # 1월 코호트, 2월 재방문
        (1, "2010-03-07", 1, "f"),                               # 3월에도 재방문
        (2, "2010-01-10", 1, "c"),                               # 1월 코호트, 이탈
        (3, "2010-02-01", 1, "d"), (3, "2010-03-01", 1, "e"),   # 2월 코호트, 3월 재방문
    ])
    m, sizes = cohort.retention_matrix(df)
    jan, feb = pd.Period("2010-01"), pd.Period("2010-02")
    assert sizes[jan] == 2 and sizes[feb] == 1
    assert m.loc[jan, 0] == 1.0
    assert m.loc[jan, 1] == 0.5          # 2명 중 1명
    assert m.loc[feb, 1] == 1.0
    assert np.isnan(m.loc[feb, 2])       # 아직 관측할 수 없는 칸은 비움


# ---------- RFM ----------
def test_rfm_scores_and_segments():
    rows = []
    for c in range(1, 11):  # 고객 c: c번 구매, 최근 구매일은 c가 클수록 최근
        for k in range(c):
            rows.append((c, f"2011-0{1 + k % 9}-01", 10.0 * c, f"{c}-{k}"))
        rows.append((c, f"2011-12-{c:02d}", 10.0, f"{c}-last"))
    r = rfm.build_rfm(tx(rows))
    assert r["R"].between(1, 5).all() and r["F"].between(1, 5).all()
    assert r.loc[10, "segment"] == "챔피언"   # 가장 최근·가장 자주
    assert r.loc[1, "segment"] == "휴면"      # 가장 오래·가장 드물게


# ---------- 퍼널 ----------
def test_funnel_monotonic_and_reproducible():
    a, b = funnel.simulate(5_000, seed=1), funnel.simulate(5_000, seed=1)
    assert a.equals(b)                                   # 같은 시드 = 같은 결과
    t = funnel.funnel_table(a)
    assert (t["users"].diff().dropna() <= 0).all()       # 단계가 갈수록 인원이 늘 수 없음
    assert t["overall_rate"].iloc[0] == 1.0


# ---------- A/B 통계 ----------
def test_norm_functions():
    assert abtest.norm_cdf(0) == pytest.approx(0.5)
    assert abtest.norm_ppf(0.975) == pytest.approx(1.95996, abs=1e-4)


def test_two_proportion_test_known_values():
    r = abtest.two_proportion_test(100, 1000, 130, 1000)
    assert r["lift"] == pytest.approx(0.30)
    assert r["z"] == pytest.approx(2.1027, abs=1e-3)
    assert r["p_value"] == pytest.approx(0.0355, abs=1e-3)
    assert r["ci"][0] > 0                                # 신뢰구간이 0을 안 걸침


def test_no_difference_not_significant():
    r = abtest.two_proportion_test(100, 1000, 100, 1000)
    assert r["p_value"] == pytest.approx(1.0)


def test_srm():
    assert abtest.srm_check(5000, 5000) == pytest.approx(1.0)
    assert abtest.srm_check(5000, 5400) < 0.001          # 비율이 크게 어긋나면 경고


def test_simulated_experiment_meets_planned_sample():
    df = abtest.simulate()
    need = abtest.sample_size_per_group(abtest.BASELINE, abtest.MDE)
    assert df.groupby("group").size().min() >= need   # 설계한 표본을 실제로 채움


def test_sample_size_reasonable():
    n = abtest.sample_size_per_group(0.03, 0.10)         # 3% → 3.3% 탐지
    assert 50_000 < n < 56_000
