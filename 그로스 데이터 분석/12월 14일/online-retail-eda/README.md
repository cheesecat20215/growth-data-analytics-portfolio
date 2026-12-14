# Online Retail II EDA

영국 온라인 소매업체의 2009-12 ~ 2011-12 거래 데이터(1,067,371행)를 탐색하고, 그로스 관점(매출·AOV·재구매·RFM)으로 정리한 프로젝트예요.

## 결과물

| 파일 | 내용 |
|---|---|
| `online_retail_II_EDA.xlsx` | 데이터 개요, 결측·취소 거래 정리, 기간·국가·상품별 집계 |
| `online_retail_II_EDA_RFM.xlsx` | 위 리포트 + RFM 고객 세분화 시트 |
| `dashboard.html` | 핵심 지표 대시보드 (브라우저로 열기) |
| `treemap.html` | 상품·국가 매출 트리맵 |

## 스크립트

| 파일 | 역할 |
|---|---|
| `eda_analysis.py` | 데이터 불러오기·정제·집계 함수 |
| `eda_build_excel.py`, `eda_rfm_sheets.py` | 엑셀 리포트 생성 |
| `dash_data.py`, `build_dashboard.py` | 대시보드 데이터 추출 → HTML 생성 |
| `treemap_data.py`, `build_treemap.py` | 트리맵 데이터 추출 → HTML 생성 |

## 다시 실행하기

원본 데이터(`online_retail_II.xlsx`, 45MB)는 용량 때문에 저장소에 넣지 않았어요. [UCI Machine Learning Repository — Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii)에서 받아 이 폴더에 두세요.

```powershell
pip install pandas numpy openpyxl python-calamine
python eda_build_excel.py online_retail_II.xlsx online_retail_II_EDA_RFM.xlsx
python dash_data.py online_retail_II.xlsx dashboard_data.json
python build_dashboard.py
python treemap_data.py online_retail_II.xlsx treemap_data.json
python build_treemap.py
```
