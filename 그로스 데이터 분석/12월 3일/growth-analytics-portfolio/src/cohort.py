"""① 코호트 리텐션 분석 — '처음 산 달'이 같은 고객끼리 묶어, 몇 달 뒤에도 다시 사는지 본다."""
from __future__ import annotations

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import numpy as np
import pandas as pd

from common import ACCENT, MUTED, easy, interview, p, save, title


def retention_matrix(df: pd.DataFrame, last_full_month: pd.Period | None = None) -> tuple[pd.DataFrame, pd.Series]:
    """행 = 첫 구매 월(코호트), 열 = 경과 개월 수, 값 = 그 달에 다시 구매한 고객 비율."""
    d = df[["customer_id", "invoice_date"]].copy()
    d["m"] = d["invoice_date"].dt.year * 12 + d["invoice_date"].dt.month - 1   # 월을 정수로 (계산 빠르게)
    if last_full_month is not None:
        d = d[d["m"] <= last_full_month.year * 12 + last_full_month.month - 1]
    d["c"] = d.groupby("customer_id")["m"].transform("min")
    d["age"] = d["m"] - d["c"]
    active = (d.drop_duplicates(["customer_id", "age"])
                .groupby(["c", "age"])["customer_id"].nunique().unstack(fill_value=0))
    sizes = active[0]
    matrix = active.div(sizes, axis=0).astype(float)
    # 아직 도래하지 않은 칸(관측 불가)은 비워 둔다
    max_m = d["m"].max()
    for c in matrix.index:
        matrix.loc[c, matrix.columns > (max_m - c)] = np.nan
    to_period = lambda i: pd.Period(year=i // 12, month=i % 12 + 1, freq="M")
    matrix.index = [to_period(i) for i in matrix.index]
    sizes.index = matrix.index
    return matrix, sizes


def chart_heatmap(matrix: pd.DataFrame, sizes: pd.Series, max_age: int = 12) -> str:
    m = matrix.loc[:, 1:max_age]
    fig, ax = plt.subplots(figsize=(11, 7.5))
    im = ax.imshow(m.values, cmap="Purples", vmin=0, vmax=np.nanmax(m.values), aspect="auto")
    for i in range(m.shape[0]):
        for j in range(m.shape[1]):
            v = m.values[i, j]
            if not np.isnan(v):
                ax.text(j, i, f"{v * 100:.0f}", ha="center", va="center", fontsize=7.5,
                        color="white" if v > np.nanmax(m.values) * 0.55 else "#1F2937")
    ax.set_xticks(range(m.shape[1]), [f"M{a}" for a in m.columns])
    ax.set_yticks(range(m.shape[0]), [f"{c} (n={sizes[c]:,})" for c in m.index], fontsize=8)
    ax.set_xlabel("첫 구매 후 경과 개월")
    title(ax, "월별 코호트 리텐션 (%) — 첫 구매 후 N개월째에 다시 구매한 고객 비율")
    fig.colorbar(im, ax=ax, fraction=0.025, format=FuncFormatter(lambda x, _: f"{x * 100:.0f}%"))
    return save(fig, "cohort_heatmap.png")


def chart_curve(matrix: pd.DataFrame, max_age: int = 12) -> str:
    m = matrix.loc[:, 0:max_age]
    first = matrix.index[0]
    rest = m.drop(index=first)
    avg = rest.mean()
    fig, ax = plt.subplots(figsize=(9, 4.2))
    for c in rest.index:
        ax.plot(rest.columns, rest.loc[c], color=MUTED, alpha=0.25, linewidth=1)
    ax.plot(avg.index, avg.values, color=ACCENT, linewidth=3, marker="o", label="평균 (첫 코호트 제외)")
    ax.plot(m.columns, m.loc[first], color="#F59E0B", linewidth=2, linestyle="--", label=f"{first} 코호트 (기존 고객 포함)")
    for a in (1, 3, 6, 12):
        if a in avg.index and not np.isnan(avg[a]):
            ax.annotate(p(avg[a]), (a, avg[a]), textcoords="offset points", xytext=(0, 9), ha="center",
                        color=ACCENT, fontsize=9, fontweight="bold")
    ax.set_ylim(0, 1.05)
    ax.yaxis.set_major_formatter(lambda x, _: f"{x * 100:.0f}%")
    ax.set_xlabel("첫 구매 후 경과 개월")
    ax.grid(axis="y", alpha=0.25)
    ax.legend(frameon=False)
    title(ax, "리텐션 커브 — 시간이 지나며 몇 %가 남는가")
    return save(fig, "retention_curve.png")


def run(df: pd.DataFrame) -> str:
    last_full = (df["invoice_date"].max().to_period("M") - 1)  # 마지막 달은 일부만 있어 제외
    matrix, sizes = retention_matrix(df, last_full)
    heat = chart_heatmap(matrix, sizes)
    curve = chart_curve(matrix)

    first = matrix.index[0]
    rest = matrix.drop(index=first)
    m1, m3, m6 = (rest[a].mean() for a in (1, 3, 6))
    m1_by = rest[1].dropna()
    best, worst = m1_by.idxmax(), m1_by.idxmin()
    first_m1 = matrix.loc[first, 1]
    m12 = rest[12].mean() if 12 in rest.columns else float("nan")

    season_line = (f"- **M12({p(m12)})가 M6({p(m6)})보다 오히려 높다** → 1년 뒤 같은 시즌(연말 선물)에 다시 사는 **계절성**. "
                   "11월 말에 작년 이맘때 구매 고객 대상 리마인드 캠페인이 효과적일 수 있다."
                   if m12 > m6 else f"- M12 리텐션은 {p(m12)}로, 1년 뒤에도 신규 고객의 약 {m12 * 100:.0f}%가 남는다.")
    if worst.month in (11, 12, 1):
        worst_line = (f"- M1이 가장 낮은 코호트는 **{worst} ({p(m1_by[worst])})** → 연말 선물 시즌에 들어온 "
                      "**일회성 고객**이 많다는 가설과 맞는다. 시즌 신규 고객은 별도 온보딩이 필요하다.")
    else:
        worst_line = f"- M1이 가장 낮은 코호트는 {worst} ({p(m1_by[worst])}) → 그 달의 유입 채널·프로모션을 점검할 필요가 있다."

    return f"""## ① 코호트 리텐션 분석 — "한 번 산 고객이 다시 오나?"

**데이터:** 실제 이커머스 거래 {len(df):,}건 · 고객 {df['customer_id'].nunique():,}명 · {df['invoice_date'].min():%Y-%m} ~ {last_full}

![코호트 히트맵]({heat})

![리텐션 커브]({curve})

### 핵심 발견
| 지표 | 값 |
|---|---:|
| 평균 M1 리텐션 (다음 달 재구매율) | **{p(m1)}** |
| 평균 M3 리텐션 | {p(m3)} |
| 평균 M6 리텐션 | {p(m6)} |
| 평균 M12 리텐션 | {p(m12)} |
| M1 가장 높은 코호트 | {best} ({p(m1_by[best])}) |
| M1 가장 낮은 코호트 | {worst} ({p(m1_by[worst])}) |

- 신규 고객의 **약 {100 - m1 * 100:.0f}%는 다음 달에 돌아오지 않는다.** 첫 구매 직후(M0→M1)가 이탈이 가장 큰 구간 → **첫 구매 후 30일 안의 재구매 유도(쿠폰·추천 메일)**가 가장 효과가 클 지점.
- 첫 달을 넘긴 뒤에는 곡선이 거의 평평하다 (M1 {p(m1)} → M6 {p(m6)}) → **첫 달만 버티면 오래 남는 고객**이 된다. 승부처는 첫 30일.
{season_line}
- **{first} 코호트의 M1 리텐션은 {p(first_m1)}로 유독 높다.** 데이터가 이 달부터 시작돼서, 이전부터 오던 **기존 단골이 '신규'로 잘못 섞였기 때문**(왼쪽 절단, left-censoring). 그래서 평균에서는 제외했다.
{worst_line}

{easy("같은 달에 처음 온 손님끼리 한 반으로 묶고, '다음 달에도 다시 온 학생 비율'을 반별로 출석부처럼 적은 게 히트맵이에요. 색이 진할수록 많이 돌아온 거예요.")}

{interview("월별 코호트 리텐션을 분석해 신규 고객 이탈이 첫 달에 집중된다는 점을 찾고, 30일 내 재구매 유도를 우선순위로 제안했습니다. 데이터 시작 시점의 기존 고객이 섞이는 왼쪽 절단 편향도 보정했습니다.")}
"""
