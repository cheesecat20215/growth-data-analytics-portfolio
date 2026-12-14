"""Build the EDA Excel report for Online Retail II.

Usage: python eda_build_excel.py <source.xlsx> <output.xlsx>
"""
import sys

import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.formatting.rule import ColorScaleRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as L

import eda_analysis

FONT = "Arial"
NAVY = "1F3A5F"
F_BASE = Font(name=FONT, size=10)
F_HDR = Font(name=FONT, size=10, bold=True, color="FFFFFF")
F_TITLE = Font(name=FONT, size=16, bold=True, color=NAVY)
F_SUB = Font(name=FONT, size=12, bold=True, color=NAVY)
F_NOTE = Font(name=FONT, size=9, italic=True, color="666666")
F_BOLD = Font(name=FONT, size=10, bold=True)
FILL_HDR = PatternFill("solid", fgColor=NAVY)
FILL_TOTAL = PatternFill("solid", fgColor="E8EEF5")
FILL_KPI = PatternFill("solid", fgColor="F3F6FA")
THIN = Side(style="thin", color="D0D7E2")
BORDER = Border(top=THIN, bottom=THIN, left=THIN, right=THIN)

GBP = '£#,##0;(£#,##0);"-"'
GBP2 = '£#,##0.00;(£#,##0.00);"-"'
INT = '#,##0;(#,##0);"-"'
DEC = '#,##0.00'
PCT = '0.0%;(0.0%);"-"'
HEAT_RULE = dict(start_type="min", start_color="FFFFFF", mid_type="percentile",
                 mid_value=50, mid_color="9EC5E8", end_type="max", end_color="1F3A5F")


def q(sheet: str) -> str:
    return f"'{sheet}'"


def title(ws, text: str, sub: str | None = None) -> None:
    ws["A1"] = text
    ws["A1"].font = F_TITLE
    if sub:
        ws["A2"] = sub
        ws["A2"].font = F_NOTE
    ws.sheet_view.showGridLines = False


def section(ws, row: int, col: int, text: str) -> None:
    c = ws.cell(row=row, column=col, value=text)
    c.font = F_SUB


def note(ws, row: int, col: int, text: str) -> None:
    c = ws.cell(row=row, column=col, value=text)
    c.font = F_NOTE


def header(ws, row: int, col: int, labels: list[str]) -> None:
    for i, lab in enumerate(labels):
        c = ws.cell(row=row, column=col + i, value=lab)
        c.font, c.fill, c.border = F_HDR, FILL_HDR, BORDER
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)


def write_df(ws, df: pd.DataFrame, row: int, col: int,
             fmts: dict | None = None) -> tuple[int, int]:
    """Write df with header at `row`; return (first_data_row, last_data_row)."""
    fmts = fmts or {}
    header(ws, row, col, [str(c) for c in df.columns])
    for r_i, rec in enumerate(df.itertuples(index=False), start=row + 1):
        for c_i, (name, val) in enumerate(zip(df.columns, rec), start=col):
            if pd.isna(val):
                val = None
            elif hasattr(val, "item"):
                val = val.item()
            cell = ws.cell(row=r_i, column=c_i, value=val)
            cell.font, cell.border = F_BASE, BORDER
            if name in fmts:
                cell.number_format = fmts[name]
    return row + 1, row + len(df)


def formula_col(ws, col: int, first: int, last: int, label: str, hdr_row: int,
                make, fmt: str) -> None:
    header(ws, hdr_row, col, [label])
    for r in range(first, last + 1):
        c = ws.cell(row=r, column=col, value=make(r))
        c.font, c.border, c.number_format = F_BASE, BORDER, fmt


def total_row(ws, row: int, label_col: int, label: str, sums: dict[int, str],
              first: int, last: int, extra: dict[int, tuple[str, str]] | None = None) -> None:
    c = ws.cell(row=row, column=label_col, value=label)
    c.font, c.fill, c.border = F_BOLD, FILL_TOTAL, BORDER
    for col, fmt in sums.items():
        cl = L(col)
        c = ws.cell(row=row, column=col, value=f"=SUM({cl}{first}:{cl}{last})")
        c.font, c.fill, c.border, c.number_format = F_BOLD, FILL_TOTAL, BORDER, fmt
    for col, (f, fmt) in (extra or {}).items():
        c = ws.cell(row=row, column=col, value=f)
        c.font, c.fill, c.border, c.number_format = F_BOLD, FILL_TOTAL, BORDER, fmt


def widths(ws, w: dict[str, float]) -> None:
    for k, v in w.items():
        ws.column_dimensions[k].width = v


def finish_chart(ch, x_title: str | None = None, y_title: str | None = None,
                 axes: bool = True, legend: bool = False) -> None:
    ch.roundedCorners = False
    ch.style = 2
    if ch.title is not None:
        ch.title.overlay = False
    if legend:
        ch.legend.position = "b"
        ch.legend.overlay = False
    else:
        ch.legend = None
    if axes:
        ch.x_axis.delete = False
        ch.y_axis.delete = False
        if x_title:
            ch.x_axis.title = x_title
            ch.x_axis.title.overlay = False
        if y_title:
            ch.y_axis.title = y_title
            ch.y_axis.title.overlay = False


def bar(ws, anchor: str, data_ref, cats_ref, chart_title: str, horizontal: bool = False,
        w: float = 18, h: float = 8, y_fmt: str | None = None, titled: bool = True) -> None:
    ch = BarChart()
    ch.type = "bar" if horizontal else "col"
    ch.title = chart_title
    ch.add_data(data_ref, titles_from_data=titled)
    ch.set_categories(cats_ref)
    ch.width, ch.height = w, h
    if horizontal:
        ch.y_axis.scaling.orientation = "minMax"
        ch.x_axis.scaling.orientation = "maxMin"
    if y_fmt:
        ch.y_axis.numFmt = y_fmt
    ch.series[0].graphicalProperties.solidFill = NAVY
    finish_chart(ch)
    ws.add_chart(ch, anchor)


# --------------------------------------------------------------------------- sheets
S_SUM, S_OV, S_CL, S_DS = "요약", "데이터 개요", "데이터 정제", "기술통계"
S_MO, S_TM, S_CT, S_PR = "월별 추이", "요일·시간대", "국가별", "상품 분석"
S_RFM, S_COH, S_CAN = "고객 분석", "코호트 리텐션", "취소 분석"


def sheet_overview(wb, R) -> None:
    ws = wb.create_sheet(S_OV)
    title(ws, "데이터 개요", "원본: online_retail_II.xlsx (시트 'Year 2009-2010' + 'Year 2010-2011' 병합, 정제 전)")
    df = R["overview"]
    first, last = write_df(ws, df[["컬럼", "자료형", "전체 행", "결측 수"]], 4, 1,
                           {"전체 행": INT, "결측 수": INT})
    formula_col(ws, 5, first, last, "결측률", 4, lambda r: f"=IF(C{r}=0,0,D{r}/C{r})", PCT)
    write_df(ws, df[["고유값 수", "예시"]], 4, 6, {"고유값 수": INT})
    r = last + 2
    section(ws, r, 1, "컬럼 설명")
    desc = [("Invoice", "송장 번호. 6자리 숫자, 'C'로 시작하면 취소, 'A'로 시작하면 회계 조정"),
            ("StockCode", "상품 코드. 5자리 숫자(+문자). POST·M·D 등은 배송비·수동입력·할인 등 비상품"),
            ("Description", "상품명"), ("Quantity", "수량. 음수는 취소·반품·재고 조정"),
            ("InvoiceDate", "송장 발행 일시"), ("Price", "단가 (파운드 £)"),
            ("Customer ID", "고객 번호 (5자리). 결측 = 비회원/미식별 거래"),
            ("Country", "고객 거주 국가")]
    write_df(ws, pd.DataFrame(desc, columns=["컬럼", "설명"]), r + 1, 1)
    r = r + len(desc) + 3
    section(ws, r, 1, "원본 샘플 (상위 10행)")
    sample = R["raw"][eda_analysis.ORIG_COLS].head(10).copy()
    sample["InvoiceDate"] = sample["InvoiceDate"].dt.strftime("%Y-%m-%d %H:%M")
    write_df(ws, sample, r + 1, 1, {"Price": GBP2})
    widths(ws, {"A": 14, "B": 14, "C": 36, "D": 12, "E": 18, "F": 12, "G": 13, "H": 16})


def sheet_cleaning(wb, R) -> dict:
    ws = wb.create_sheet(S_CL)
    title(ws, "데이터 정제 과정", "분석용 판매 데이터를 만들기 위한 단계별 필터. '남은 행 수'는 수식으로 계산")
    header(ws, 4, 1, ["단계", "정제 단계", "제거 행 수", "남은 행 수", "원본 대비"])
    ws.cell(row=5, column=1, value=0)
    ws.cell(row=5, column=2, value="원본 (두 시트 병합)")
    ws.cell(row=5, column=4, value=len(R["raw"]))
    ws.cell(row=5, column=5, value="=D5/$D$5")
    for i, (name, n) in enumerate(R["steps"].itertuples(index=False), start=1):
        r = 5 + i
        ws.cell(row=r, column=1, value=i)
        ws.cell(row=r, column=2, value=name)
        ws.cell(row=r, column=3, value=int(n))
        ws.cell(row=r, column=4, value=f"=D{r-1}-C{r}")
        ws.cell(row=r, column=5, value=f"=D{r}/$D$5")
    last = 5 + len(R["steps"])
    for r in range(5, last + 1):
        for c in range(1, 6):
            cell = ws.cell(row=r, column=c)
            cell.font, cell.border = F_BASE, BORDER
        ws.cell(row=r, column=3).number_format = INT
        ws.cell(row=r, column=4).number_format = INT
        ws.cell(row=r, column=5).number_format = PCT
    for c in range(1, 6):
        ws.cell(row=last, column=c).fill = FILL_TOTAL
        ws.cell(row=last, column=c).font = F_BOLD
    check = len(R["sales"])
    note(ws, last + 1, 2, f"검증: Python 정제 결과 행 수 = {check:,} (D{last}와 일치해야 함)")
    r = last + 3
    section(ws, r, 1, "주요 데이터 이슈")
    issues = pd.DataFrame([
        ("시트 간 기간 중복", "두 시트가 2010-12-01 ~ 2010-12-09 구간을 모두 포함 → 완전 중복 행으로 제거",
         R["overlap_rows"]),
        ("Customer ID 결측", "비회원 거래. 매출·상품 분석에는 포함, 고객·RFM·코호트 분석에서만 제외",
         R["missing_cust_rows"]),
        ("취소 송장", "별도 '취소 분석' 시트에서 분석", int(R["steps"].iloc[1, 1])),
        ("토요일 거래 없음", "데이터 수집 구조상 토요일 거래가 사실상 없음(전체 402행) → 요일 분석 시 유의", 402),
        ("2011-12월 부분 데이터", "2011-12-09까지만 존재 → 월별 추이의 마지막 달은 감소처럼 보임", None),
    ], columns=["이슈", "처리 방법 / 영향", "관련 행 수"])
    write_df(ws, issues, r + 1, 1, {"관련 행 수": INT})
    widths(ws, {"A": 18, "B": 70, "C": 14, "D": 14, "E": 12})
    return {"clean_rows": f"{q(S_CL)}!D{last}", "raw_rows": f"{q(S_CL)}!D5"}


def sheet_describe(wb, R) -> None:
    ws = wb.create_sheet(S_DS)
    title(ws, "기술통계 (정제 후 판매 데이터)", "이상치 기준: Q3 + 1.5×IQR 초과. 분포가 강하게 오른쪽으로 치우침(왜도 참고)")
    df = R["describe"]
    fmts = {c: DEC for c in df.columns if c not in ("지표", "건수", "이상치 수 (IQR)")}
    fmts.update({"건수": INT, "이상치 수 (IQR)": INT})
    first, last = write_df(ws, df, 4, 1, fmts)
    formula_col(ws, 16, first, last, "이상치 비율", 4, lambda r: f"=N{r}/B{r}", PCT)
    note(ws, last + 2, 1, "해석: 중앙값이 평균보다 크게 낮음 → 소수의 대량 주문(도매성 거래)이 평균을 끌어올림. "
         "평균 대신 중앙값 기준 해석 권장.")
    widths(ws, {"A": 18, **{L(i): 12 for i in range(2, 17)}})


def sheet_monthly(wb, R) -> dict:
    ws = wb.create_sheet(S_MO)
    title(ws, "월별 추이", "고객수는 Customer ID가 있는 거래 기준. 2011-12는 9일까지의 부분 데이터")
    df = R["monthly"]
    first, last = write_df(ws, df, 4, 1, {"매출": GBP, "주문수": INT, "고객수": INT,
                                          "판매수량": INT})
    formula_col(ws, 6, first, last, "주문당 평균(AOV)", 4, lambda r: f"=B{r}/C{r}", GBP2)
    formula_col(ws, 7, first, last, "매출 전월 대비", 4,
                lambda r: '=""' if r == first else f"=B{r}/B{r-1}-1", PCT)
    formula_col(ws, 8, first, last, "매출 전년 동월 대비", 4,
                lambda r: '=""' if r - 12 < first else f"=B{r}/B{r-12}-1", PCT)
    tr = last + 1
    total_row(ws, tr, 1, "합계", {2: GBP, 3: INT, 5: INT}, first, last,
              {6: (f"=B{tr}/C{tr}", GBP2)})
    note(ws, tr + 1, 1, "고객수 합계는 월별 중복이 있어 제공하지 않음 (고유 고객수는 '고객 RFM' 시트 참고)")
    lc = LineChart()
    lc.title = "월별 매출 (£)"
    lc.add_data(Reference(ws, min_col=2, min_row=4, max_row=last), titles_from_data=True)
    lc.set_categories(Reference(ws, min_col=1, min_row=first, max_row=last))
    lc.series[0].graphicalProperties.line.solidFill = NAVY
    lc.series[0].graphicalProperties.line.width = 28000
    lc.series[0].smooth = False
    lc.y_axis.numFmt = '£#,##0'
    lc.width, lc.height = 24, 9
    finish_chart(lc)
    ws.add_chart(lc, "J4")
    bc = BarChart()
    bc.title = "월별 활성 고객수 / 주문수"
    bc.add_data(Reference(ws, min_col=3, max_col=4, min_row=4, max_row=last),
                titles_from_data=True)
    bc.set_categories(Reference(ws, min_col=1, min_row=first, max_row=last))
    bc.width, bc.height = 24, 9
    bc.series[0].graphicalProperties.solidFill = NAVY
    bc.series[1].graphicalProperties.solidFill = "9EC5E8"
    finish_chart(bc, legend=True)
    ws.add_chart(bc, "J24")
    widths(ws, {"A": 10, "B": 14, "C": 10, "D": 10, "E": 12, "F": 15, "G": 13, "H": 15})
    return {"revenue": f"{q(S_MO)}!B{tr}", "orders": f"{q(S_MO)}!C{tr}",
            "qty": f"{q(S_MO)}!E{tr}"}


def sheet_time(wb, R) -> None:
    ws = wb.create_sheet(S_TM)
    title(ws, "요일 · 시간대별 매출", "히트맵: 요일 × 시간(시) 매출 합계 (£). 색이 진할수록 매출이 큼")
    heat = R["heat"]
    hours = list(heat.columns)
    header(ws, 4, 1, ["요일"] + [f"{h}시" for h in hours] + ["합계"])
    for i, (wd, row) in enumerate(heat.iterrows(), start=5):
        ws.cell(row=i, column=1, value=wd).font = F_BOLD
        for j, v in enumerate(row.values, start=2):
            c = ws.cell(row=i, column=j, value=float(v))
            c.number_format, c.font, c.border = GBP, F_BASE, BORDER
        lc = L(1 + len(hours))
        c = ws.cell(row=i, column=2 + len(hours), value=f"=SUM(B{i}:{lc}{i})")
        c.number_format, c.font, c.border, c.fill = GBP, F_BOLD, BORDER, FILL_TOTAL
    last = 4 + len(heat)
    ws.conditional_formatting.add(f"B5:{L(1 + len(hours))}{last}", ColorScaleRule(**HEAT_RULE))
    for col in range(2, 3 + len(hours)):
        ws.column_dimensions[L(col)].width = 10
    r = last + 3
    section(ws, r, 1, "요일별")
    f1, l1 = write_df(ws, R["weekday"], r + 1, 1, {"매출": GBP, "주문수": INT})
    formula_col(ws, 4, f1, l1, "매출 비중", r + 1, lambda x: f"=B{x}/SUM(B${f1}:B${l1})", PCT)
    section(ws, r, 6, "시간대별")
    hr = R["hour"].assign(시간=lambda d: d["시간"].astype(str) + "시")
    f2, l2 = write_df(ws, hr, r + 1, 6, {"매출": GBP, "주문수": INT})
    formula_col(ws, 9, f2, l2, "매출 비중", r + 1, lambda x: f"=G{x}/SUM(G${f2}:G${l2})", PCT)
    bar(ws, f"K{r}", Reference(ws, min_col=2, min_row=r + 1, max_row=l1),
        Reference(ws, min_col=1, min_row=f1, max_row=l1), "요일별 매출 (£)", y_fmt='£#,##0')
    bar(ws, f"K{r + 17}", Reference(ws, min_col=7, min_row=r + 1, max_row=l2),
        Reference(ws, min_col=6, min_row=f2, max_row=l2), "시간대별 매출 (£)", y_fmt='£#,##0')
    ws.column_dimensions["A"].width = 8


def sheet_country(wb, R) -> dict:
    ws = wb.create_sheet(S_CT)
    title(ws, "국가별 분석", "고객수는 Customer ID 기준. 차트는 영국 제외 상위 10개국")
    df = R["countries"]
    first, last = write_df(ws, df, 4, 1, {"매출": GBP, "주문수": INT, "고객수": INT})
    formula_col(ws, 5, first, last, "매출 비중", 4, lambda r: f"=B{r}/SUM(B${first}:B${last})", PCT)
    formula_col(ws, 6, first, last, "누적 비중", 4,
                lambda r: f"=E{r}" if r == first else f"=F{r-1}+E{r}", PCT)
    formula_col(ws, 7, first, last, "주문당 평균(AOV)", 4, lambda r: f"=B{r}/C{r}", GBP2)
    tr = last + 1
    total_row(ws, tr, 1, "합계", {2: GBP, 3: INT, 4: INT}, first, last,
              {5: (f"=SUM(E{first}:E{last})", PCT), 7: (f"=B{tr}/C{tr}", GBP2)})
    note(ws, tr + 1, 1, "고객수 합계는 국가 간 중복 고객이 있을 수 있어 고유 고객수와 약간 다를 수 있음")
    bar(ws, "I4", Reference(ws, min_col=2, min_row=first + 1, max_row=first + 10),
        Reference(ws, min_col=1, min_row=first + 1, max_row=first + 10),
        "영국 제외 상위 10개국 매출 (£)", horizontal=True, w=18, h=10, y_fmt='£#,##0',
        titled=False)
    widths(ws, {"A": 22, "B": 15, "C": 10, "D": 10, "E": 11, "F": 11, "G": 15})
    return {"countries": f"COUNTA({q(S_CT)}!A{first}:A{last})",
            "uk_share": f"{q(S_CT)}!E{first}"}


def sheet_products(wb, R, rev_ref: str) -> dict:
    ws = wb.create_sheet(S_PR)
    title(ws, "상품 분석", "ABC 분석: 매출 누적 80%까지 A, 95%까지 B, 나머지 C")
    section(ws, 4, 1, "ABC 등급 요약")
    f0, l0 = write_df(ws, R["abc"], 5, 1, {"상품수": INT, "매출": GBP})
    formula_col(ws, 4, f0, l0, "상품 비중", 5, lambda r: f"=B{r}/SUM(B${f0}:B${l0})", PCT)
    formula_col(ws, 5, f0, l0, "매출 비중", 5, lambda r: f"=C{r}/SUM(C${f0}:C${l0})", PCT)
    total_row(ws, l0 + 1, 1, "합계", {2: INT, 3: GBP}, f0, l0)
    r = l0 + 4
    fm = {"판매수량": INT, "매출": GBP, "주문수": INT, "평균단가": GBP2}
    section(ws, r, 1, "매출 상위 20개 상품")
    f1, l1 = write_df(ws, R["top_rev"], r + 1, 1, fm)
    formula_col(ws, 8, f1, l1, "전체 매출 비중", r + 1, lambda x: f"=D{x}/{rev_ref}", PCT)
    r2 = l1 + 3
    section(ws, r2, 1, "판매수량 상위 20개 상품")
    f2, l2 = write_df(ws, R["top_qty"], r2 + 1, 1, fm)
    formula_col(ws, 8, f2, l2, "전체 매출 비중", r2 + 1, lambda x: f"=D{x}/{rev_ref}", PCT)
    bar(ws, "J4", Reference(ws, min_col=4, min_row=r + 1, max_row=f1 + 9),
        Reference(ws, min_col=2, min_row=f1, max_row=f1 + 9),
        "매출 상위 10개 상품 (£)", horizontal=True, w=20, h=10, y_fmt='£#,##0')
    widths(ws, {"A": 11, "B": 38, "C": 12, "D": 14, "E": 12, "F": 10, "G": 11, "H": 14})
    return {"products": f"{q(S_PR)}!B{l0 + 1}", "a_share": f"{q(S_PR)}!D{f0}"}


def sheet_rfm(wb, R) -> dict:
    ws = wb.create_sheet(S_RFM)
    snap = R["snapshot"].strftime("%Y-%m-%d")
    title(ws, "고객 분석 (세그먼트 · 구매빈도 · 집중도)", f"Customer ID 보유 거래 기준. 기준일 {snap}. "
          "R(최근성)·F(구매횟수)를 5분위 점수화하여 세그먼트 분류")
    section(ws, 4, 1, "RFM 세그먼트")
    seg = R["seg"].rename(columns={"평균_최근성_일": "평균 최근성(일)",
                                   "평균_구매횟수": "평균 구매횟수", "평균_구매액": "평균 구매액"})
    f1, l1 = write_df(ws, seg, 5, 1, {"고객수": INT, "평균 최근성(일)": "#,##0",
                                      "평균 구매횟수": DEC, "평균 구매액": GBP, "총매출": GBP})
    formula_col(ws, 7, f1, l1, "고객 비중", 5, lambda r: f"=B{r}/SUM(B${f1}:B${l1})", PCT)
    formula_col(ws, 8, f1, l1, "매출 비중", 5, lambda r: f"=F{r}/SUM(F${f1}:F${l1})", PCT)
    tr = l1 + 1
    total_row(ws, tr, 1, "합계", {2: INT, 6: GBP}, f1, l1)
    rules = pd.DataFrame([
        ("챔피언", "R≥4, F≥4", "최근에 자주 구매 — VIP 혜택·신상품 우선 노출"),
        ("충성 고객", "R≥3, F≥3", "꾸준한 구매 — 업셀·멤버십"),
        ("신규·최근 고객", "R≥4, F≤2", "최근 첫 구매 — 재구매 유도 온보딩"),
        ("이탈 위험", "R≤2, F≥3", "과거 우수 고객이 최근 미구매 — 윈백 캠페인 우선"),
        ("휴면", "R≤2, F≤2", "오래전 1~2회 구매 — 저비용 리마케팅"),
        ("관심 필요", "그 외", "중간 수준 — 개인화 추천")],
        columns=["세그먼트", "규칙 (점수 1~5)", "액션 제안"])
    r = tr + 3
    section(ws, r, 1, "세그먼트 정의")
    write_df(ws, rules, r + 1, 1)
    r = r + len(rules) + 4
    section(ws, r, 1, "구매 횟수 분포")
    f2, l2 = write_df(ws, R["freq"], r + 1, 1, {"고객수": INT, "매출": GBP})
    formula_col(ws, 4, f2, l2, "고객 비중", r + 1, lambda x: f"=B{x}/SUM(B${f2}:B${l2})", PCT)
    formula_col(ws, 5, f2, l2, "매출 비중", r + 1, lambda x: f"=C{x}/SUM(C${f2}:C${l2})", PCT)
    r = l2 + 3
    section(ws, r, 1, "고객 매출 집중도 (파레토)")
    f3, l3 = write_df(ws, R["pareto"], r + 1, 1,
                      {"상위 고객 비율": "0%", "고객수": INT, "매출": GBP})
    formula_col(ws, 4, f3, l3, "전체 고객 매출 중 비중", r + 1, lambda x: f"=C{x}/$F${tr}", PCT)
    bar(ws, "J4", Reference(ws, min_col=6, min_row=5, max_row=l1),
        Reference(ws, min_col=1, min_row=f1, max_row=l1), "세그먼트별 총매출 (£)",
        y_fmt='£#,##0')
    bar(ws, "J21", Reference(ws, min_col=2, min_row=f2 - 1, max_row=l2),
        Reference(ws, min_col=1, min_row=f2, max_row=l2), "구매 횟수별 고객수")
    widths(ws, {"A": 16, "B": 16, "C": 46, "D": 14, "E": 14, "F": 15, "G": 11, "H": 11})
    repeat_row = f2  # "1회" row
    return {"customers": f"{q(S_RFM)}!B{tr}",
            "repeat": f"1-{q(S_RFM)}!D{repeat_row}",
            "top10": f"{q(S_RFM)}!D{f3 + 2}"}


def sheet_cohort(wb, R) -> dict:
    ws = wb.create_sheet(S_COH)
    title(ws, "월별 코호트 리텐션", "코호트 = 첫 구매 월. M+n = 첫 구매 n개월 후 재구매한 고객 비율 (리텐션은 수식)")
    mat = R["cohort"]
    offs = list(mat.columns)
    n = len(mat)
    section(ws, 4, 1, "리텐션율 (%)")
    header(ws, 5, 1, ["코호트", "고객수"] + [f"M+{o}" for o in offs])
    cnt_hdr = 5 + n + 4
    section(ws, cnt_hdr - 1, 1, "코호트별 활성 고객 수 (원자료)")
    header(ws, cnt_hdr, 1, ["코호트", "고객수"] + [f"M+{o}" for o in offs])
    for i, (coh, row) in enumerate(mat.iterrows()):
        rr, cr = 6 + i, cnt_hdr + 1 + i
        ws.cell(row=cr, column=1, value=coh).font = F_BOLD
        ws.cell(row=cr, column=2, value=f"=C{cr}").number_format = INT
        for j, v in enumerate(row.values, start=3):
            c = ws.cell(row=cr, column=j, value=None if pd.isna(v) else int(v))
            c.number_format, c.font, c.border = INT, F_BASE, BORDER
        ws.cell(row=rr, column=1, value=f"=A{cr}").font = F_BOLD
        c = ws.cell(row=rr, column=2, value=f"=B{cr}")
        c.number_format, c.font = INT, F_BASE
        for j in range(3, 3 + len(offs)):
            cl = L(j)
            c = ws.cell(row=rr, column=j,
                        value=f'=IF(ISNUMBER({cl}{cr}),{cl}{cr}/$B{cr},"")')
            c.number_format, c.font, c.border = "0%", F_BASE, BORDER
    last_r = 5 + n
    ws.conditional_formatting.add(
        f"D6:{L(2 + len(offs))}{last_r}",
        ColorScaleRule(start_type="num", start_value=0, start_color="FFFFFF",
                       mid_type="num", mid_value=0.25, mid_color="9EC5E8",
                       end_type="num", end_value=0.5, end_color="1F3A5F"))
    avg_r = last_r + 1
    ws.cell(row=avg_r, column=1, value="평균").font = F_BOLD
    for j in range(3, 3 + len(offs)):
        cl = L(j)
        c = ws.cell(row=avg_r, column=j, value=f'=IFERROR(AVERAGE({cl}6:{cl}{last_r}),"")')
        c.number_format, c.font, c.fill = "0%", F_BOLD, FILL_TOTAL
    note(ws, avg_r + 1, 1, "2009-12 코호트는 데이터 시작 이전부터의 기존 고객이 섞여 리텐션이 과대 추정됨. 이후 코호트의 M+1은 대체로 15~25%.")
    widths(ws, {"A": 10, "B": 9, **{L(j): 7 for j in range(3, 3 + len(offs))}})
    return {"m1": f"{q(S_COH)}!D{avg_r}"}


def sheet_cancel(wb, R) -> dict:
    ws = wb.create_sheet(S_CAN)
    title(ws, "취소 분석", "취소 송장 = Invoice가 'C'로 시작. 금액은 양수로 표시 (중복 제거 후)")
    df = R["c_month"]
    first, last = write_df(ws, df, 4, 1, {"전체 송장수": INT, "취소 송장수": INT,
                                          "취소 금액": GBP})
    formula_col(ws, 5, first, last, "취소율 (송장 기준)", 4, lambda r: f"=C{r}/B{r}", PCT)
    tr = last + 1
    total_row(ws, tr, 1, "합계", {2: INT, 3: INT, 4: GBP}, first, last,
              {5: (f"=C{tr}/B{tr}", PCT)})
    lc = LineChart()
    lc.title = "월별 취소율"
    lc.add_data(Reference(ws, min_col=5, min_row=4, max_row=last), titles_from_data=True)
    lc.set_categories(Reference(ws, min_col=1, min_row=first, max_row=last))
    lc.series[0].graphicalProperties.line.solidFill = "C0392B"
    lc.series[0].smooth = False
    lc.y_axis.numFmt = "0%"
    lc.width, lc.height = 20, 8
    finish_chart(lc)
    ws.add_chart(lc, "S4")
    section(ws, 3, 7, "취소 금액 상위 10개국")
    c = R["c_country"].rename(columns={"취소_송장수": "취소 송장수", "취소_금액": "취소 금액"})
    write_df(ws, c, 4, 7, {"취소 송장수": INT, "취소 금액": GBP})
    section(ws, 17, 7, "취소 건수 상위 15개 상품")
    write_df(ws, R["c_prod"], 18, 7, {"취소수량": INT, "취소건수": INT, "취소금액": GBP})
    widths(ws, {"A": 10, "B": 12, "C": 12, "D": 13, "E": 13, "F": 3, "G": 16, "H": 36,
                "I": 12, "J": 10, "K": 12})
    return {"cancel_rate": f"{q(S_CAN)}!E{tr}", "cancel_amt": f"{q(S_CAN)}!D{tr}"}


def insights(R) -> list[str]:
    m = R["monthly"]
    full = m[m["월"] != "2011-12"]
    peak = full.loc[full["매출"].idxmax()]
    y1 = m[(m["월"] >= "2009-12") & (m["월"] <= "2010-11")]["매출"].sum()
    y2 = m[(m["월"] >= "2010-12") & (m["월"] <= "2011-11")]["매출"].sum()
    ct = R["countries"]
    uk = ct.iloc[0]["매출"] / ct["매출"].sum()
    nxt = ct.iloc[1:4]["국가"].tolist()
    heat = R["heat"]
    peak_hr = heat.sum(axis=0).idxmax()
    wd = R["weekday"].set_index("요일")["매출"]
    rfm = R["rfm"]
    top10 = rfm["M"].sort_values(ascending=False).head(int(len(rfm) * .1)).sum() / rfm["M"].sum()
    one = (rfm["F"] == 1).mean()
    seg = R["seg"].set_index("세그먼트")
    risk = seg.loc["이탈 위험"] if "이탈 위험" in seg.index else None
    abc = R["abc"].set_index("등급")
    a_share = abc.loc["A", "상품수"] / abc["상품수"].sum()
    coh = R["cohort"]
    m1 = (coh[1] / coh[0]).mean()
    cancel = R["n_cancel_inv"] / R["n_all_inv"]
    top_p = R["top_rev"].iloc[0]
    out = [
        f"[계절성] 매년 9~11월 매출이 급증하며, 최고 매출 월은 {peak['월']} (£{peak['매출']:,.0f}). "
        "연말 선물 수요 중심의 사업 구조 → 재고·마케팅은 3분기부터 준비 필요.",
        f"[성장] 12개월 기준 매출: 2009-12~2010-11 £{y1:,.0f} → 2010-12~2011-11 £{y2:,.0f} "
        f"({y2 / y1 - 1:+.1%}).",
        f"[국가] 영국이 매출의 {uk:.1%}를 차지하는 내수 중심 구조. 해외는 {', '.join(nxt)} 순.",
        f"[시간] 매출은 평일 {peak_hr}시 전후에 집중, 토요일 거래는 사실상 없음. "
        f"요일 중 최대 매출은 {wd.idxmax()}요일.",
        f"[상품] 전체 상품의 {a_share:.1%}(A등급)가 매출 80%를 차지. 매출 1위는 "
        f"'{top_p['상품명']}' (£{top_p['매출']:,.0f}).",
        f"[고객] 상위 10% 고객이 고객 매출의 {top10:.1%}를 차지하고, 1회 구매 고객 비율은 {one:.1%}. "
        "도매·리셀러성 대량 구매 고객의 비중이 큼.",
        f"[리텐션] 첫 구매 다음 달 재구매율 평균 {m1:.1%}. 첫 구매 후 1개월 내 재구매 유도가 핵심 과제.",
    ]
    if risk is not None:
        out.append(f"[이탈 위험] '이탈 위험' 세그먼트 {int(risk['고객수']):,}명이 과거 £{risk['총매출']:,.0f}의 "
                   "매출을 기여 → 윈백 캠페인 1순위.")
    out.append(f"[취소] 전체 송장의 {cancel:.1%}가 취소 송장. 원본 행의 약 23%는 Customer ID 결측으로 "
               "고객 단위 분석에서 제외됨.")
    return out


def sheet_summary(ws, R, refs: dict) -> None:
    title(ws, "Online Retail II — EDA 요약",
          f"분석 기간 {R['raw']['InvoiceDate'].min():%Y-%m-%d} ~ {R['raw']['InvoiceDate'].max():%Y-%m-%d} · "
          "영국 기반 온라인 선물용품 소매업체 거래 데이터 · 통화 £(GBP)")
    section(ws, 4, 2, "핵심 지표 (정제 후 판매 데이터 기준, 각 시트와 수식으로 연결)")
    kpis = [
        ("총 매출", f"={refs['revenue']}", GBP),
        ("총 주문수 (송장)", f"={refs['orders']}", INT),
        ("주문당 평균 금액 (AOV)", f"={refs['revenue']}/{refs['orders']}", GBP2),
        ("총 판매 수량", f"={refs['qty']}", INT),
        ("고유 고객수 (ID 보유)", f"={refs['customers']}", INT),
        ("판매 상품수 (SKU)", f"={refs['products']}", INT),
        ("판매 국가수", f"={refs['countries']}", INT),
        ("영국 매출 비중", f"={refs['uk_share']}", PCT),
        ("재구매 고객 비율 (2회 이상)", f"={refs['repeat']}", PCT),
        ("상위 10% 고객 매출 비중", f"={refs['top10']}", PCT),
        ("RFM 챔피언 세그먼트 매출 비중", f"={refs['champ_share']}", PCT),
        ("첫 구매 다음 달 리텐션 (평균)", f"={refs['m1']}", PCT),
        ("취소율 (송장 기준)", f"={refs['cancel_rate']}", PCT),
        ("원본 행 수", f"={refs['raw_rows']}", INT),
        ("정제 후 분석 행 수", f"={refs['clean_rows']}", INT),
    ]
    for i, (lab, f, fmt) in enumerate(kpis):
        r = 5 + i
        a = ws.cell(row=r, column=2, value=lab)
        b = ws.cell(row=r, column=3, value=f)
        a.font, a.fill, a.border = F_BASE, FILL_KPI, BORDER
        b.font, b.border, b.number_format = Font(name=FONT, size=11, bold=True, color=NAVY), \
            BORDER, fmt
        b.alignment = Alignment(horizontal="right")
    r = 5 + len(kpis) + 2
    section(ws, r, 2, "주요 인사이트")
    for i, text in enumerate(insights(R), start=1):
        c = ws.cell(row=r + i, column=2, value=f"{i}. {text}")
        c.font = F_BASE
        c.alignment = Alignment(wrap_text=True, vertical="top")
        ws.merge_cells(start_row=r + i, start_column=2, end_row=r + i, end_column=6)
        ws.row_dimensions[r + i].height = 32
    r = r + len(insights(R)) + 2
    section(ws, r, 2, "시트 안내")
    guide = [(S_OV, "컬럼 구조·결측·샘플"), (S_CL, "정제 단계와 데이터 이슈"),
             (S_DS, "수량·단가·매출 분포와 이상치"), (S_MO, "월별 매출·주문·고객·AOV 추이"),
             (S_TM, "요일×시간 히트맵"), (S_CT, "국가별 매출·비중"),
             (S_PR, "ABC 분석, 상위 상품"), (S_RFM, "세그먼트 개요, 구매 빈도, 파레토"),
             ("RFM 분석", "RFM 정의·점수 구간·R×F 그리드·총점·세그먼트"),
             ("RFM 고객목록", "고객별 R·F·M 값과 점수, 세그먼트 (필터 가능)"),
             (S_COH, "월별 코호트 리텐션"), (S_CAN, "취소율 추이, 취소 국가·상품")]
    for i, (s, d) in enumerate(guide, start=1):
        a = ws.cell(row=r + i, column=2, value=s)
        a.hyperlink = f"#{q(s)}!A1"
        a.font = Font(name=FONT, size=10, color="1F5FBF", underline="single")
        ws.cell(row=r + i, column=3, value=d).font = F_BASE
    widths(ws, {"A": 2, "B": 34, "C": 20, "D": 20, "E": 20, "F": 40})


def build(src: str, out: str) -> None:
    R = eda_analysis.run(src)
    wb = Workbook()
    ws_sum = wb.active
    ws_sum.title = S_SUM
    refs = {}
    sheet_overview(wb, R)
    refs |= sheet_cleaning(wb, R)
    sheet_describe(wb, R)
    refs |= sheet_monthly(wb, R)
    sheet_time(wb, R)
    refs |= sheet_country(wb, R)
    refs |= sheet_products(wb, R, refs["revenue"])
    refs |= sheet_rfm(wb, R)
    import eda_rfm_sheets
    refs |= eda_rfm_sheets.add_rfm_sheets(wb, R)
    refs |= sheet_cohort(wb, R)
    refs |= sheet_cancel(wb, R)
    sheet_summary(ws_sum, R, refs)
    wb.calculation.fullCalcOnLoad = True
    wb.save(out)
    print("saved", out)


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2])
