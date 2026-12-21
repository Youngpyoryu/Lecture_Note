# Python File & Data Processing — 핵심 실습 데이터

기준: 03.Python File & Data Processing(8).pdf. 단원별 대표 데이터만 사용합니다. 총 13개 입력 파일이며, 출력 파일과 정답 코드는 포함하지 않습니다. 강의안과 파일명·일부 입력값이 다를 수 있습니다.

## 시작 방법
- ZIP을 압축 해제하고 해당 Chapter 폴더를 VS Code에서 엽니다. 터미널의 현재 작업 폴더도 같은 위치로 맞춥니다.
- Chapter 1~4는 표준 라이브러리로 실습합니다(Pydantic은 선택). Chapter 5는 `uv init --python 3.12` (새 프로젝트에서만), `uv add pandas==2.2.3`으로 준비하고 `uv run python main.py`로 실행합니다.
- CSV는 UTF-8입니다. Excel에서 재저장하면 앞자리 0, 공백, 빈 문자열이 바뀔 수 있으므로 VS Code로 편집하세요.
- 쓰기/오류 실습은 원본을 복사하거나 다른 파일명으로 저장합니다. 손상된 원본은 ZIP에서 다시 꺼낼 수 있습니다.

## Chapter 1 — 파일 형식 (3~15p)
- `data.txt`, `data.csv`, `data.json`: 동일한 홍길동/25/개발팀 데이터. 세 파일을 읽고 나이를 정수로 맞추어 딕셔너리 비교. TXT로 read/readline/readlines/seek, open 모드 실습도 가능.
- 슬라이드의 note.txt, message.txt, user.* 등 대신 위 파일을 사용합니다. 쓰기는 별도 파일에 수행합니다.
- 직원 성과 분석(10~12p)은 Chapter 2의 students.csv를 복사하거나 상대 경로로 읽습니다. 5명 평균 83.0. 11p에 나온 3명 평균은 85.0이므로 5명 데이터를 기준으로 실습합니다.
- pathlib 실습은 `Path("data.csv")`, `Path.cwd()`, `Path(__file__).resolve().parent`, `Path(".").glob("*.csv")` 사용. 필요하면 `data/`에 복사해 기존 예제 경로를 재현합니다.
- 인코딩 실습은 data.txt의 사본을 VS Code의 'Save with Encoding'으로 UTF-8 with BOM 또는 CP949로 저장하거나 `Path("data_cp949.txt").write_text(Path("data.txt").read_text(encoding="utf-8"), encoding="cp949")`로 생성합니다.

## Chapter 2 — CSV (16~27p)
- `students.csv`: id, name, department, score 5명. reader/DictReader, 헤더 처리, 정수 변환, 직원 집계와 쓰기에 공통 사용. 평균 83.0, 80점 이상 3명, 부서별 개발팀 2/기획팀 2/영업팀 1명.
- `orders.csv`: 필드 부족(1001), 빈 필드(1002), 필드 초과(1003). DictReader의 None 값/빈 문자열/None 키를 비교합니다.
- 구조 검증용 파일은 orders.csv의 복사본을 만들어 헤더만 수정(필수 price 삭제, price 중복)하거나 빈 파일을 만듭니다. 정상 파일은 Chapter 6의 data/orders.csv를 사용할 수 있습니다(헤더는 정상, 일부 값 오류는 별도 검증 대상). 따옴표 CSV는 강의안의 문자열 예제로 진행합니다.
- DictWriter 출력은 result.csv 또는 excellent.csv 등 새 이름으로 저장합니다.

## Chapter 3 — JSON (28~43p)
- `user.json`: name, age를 가진 객체. load/dump/loads/dumps, 필수 키, get 기본값, Pydantic 연습. department가 없으므로 get 기본값 확인 가능. 이름이나 나이를 삭제하거나 바꾼 사본으로 검증 오류 재현.
- `employees.json`: company와 employees를 가진 중첩 객체. Python 총 4회, 보유 직원 3명; SQL, Java, Docker, FastAPI 각 1회. set() 실습은 데이터를 다시 읽고 수행(원본 중복 보존). 기술의 배열 순서는 set 사용 시 달라질 수 있습니다.
- 39p의 정수 검증 함수는 Chapter 4 주문 데이터 또는 Chapter 6 test_orders.csv로 확장 실습.

## Chapter 4 — 검증·전처리 (44~56p)
- `orders.csv`: 정상/오류 주문 7건. 원본 값, 필수값, 형식, 범위, 다중 오류, 정상·오류 분리, logging 실습. 정상 3건, 오류 4건 (quantity ≥ 1, price ≥ 0).
- `students.csv`: id,name,score 2건. CSV→JSON으로 저장하고, 생성한 students.json으로 JSON→CSV 역변환. JSON→CSV 예제의 fieldnames는 실제 데이터에 맞게 ["id", "name", "score"]로 변경합니다.
- 예외 처리는 존재하지 않는 이름으로 파일을 열거나, 변환한 JSON의 사본에서 닫는 괄호를 삭제하여 재현합니다. 중첩 JSON 평탄화는 Chapter 3 employees.json을 활용하거나 강의안의 contact 예시를 직접 작성합니다.

## Chapter 5 — Pandas (57~83p)
- `employees.csv`: 공통 직원 5명. 탐색, describe, loc/iloc, Boolean Mask, copy, groupby, CSV/JSON 저장에 사용.
- `orders.csv`: 상품 ID·주문 번호·수량·가격·메모를 포함한 12행. 원본 보존, 벡터화, 형식·범위 검증, 중복 검사, 열 관리, 집계, merge/concat에 공통 사용. 처음 3행은 정상 수치 계산 예제입니다.
- 파일 읽기 예시의 경로는 현재 폴더 기준 employees.csv 또는 orders.csv로 맞춥니다.

### 재사용 예시 (Pandas)
```python
import pandas as pd
employees = pd.read_csv("employees.csv")
raw = pd.read_csv("orders.csv", dtype="string", keep_default_na=False)
```
- 직원 결측값 예제(66,72p): `missing_employees = employees.copy(); missing_employees.loc[1, "score"] = float("nan")` 로 결측값을 만들어 연습. 이 경우 전체 평균은 80.75로 강의안의 81.25와 다릅니다. 강의안과 똑같은 결과가 필요하면 아래 데이터로 생성합니다.
```python
missing_employees = pd.DataFrame({
    "name": ["Kim", "Lee", "Park", "Choi", "Jung"],
    "department": ["IT", "HR", "IT", "HR", "IT"],
    "score": [90, None, 80, 70, 85],
})
```
- 금액 계산(62,67p): `products = raw.iloc[:3][["product", "quantity", "price"]].copy()` 후 quantity와 price를 `astype(int)`로 변환. 벡터화 결과는 70000, 60000, 250000.
- 문자열/결측값/수량 검증(68~70,77~79p): `s = raw["quantity"].str.strip()`으로 시작. 강의안에 있는 None, NaN, pd.NA 예시는 Series를 코드로 직접 만듭니다. 이 데이터의 수량만 검증하면 정상 7행, 오류 5행입니다.
- 중복 검사(80p): `ids = raw["order_id"].str.strip(); duplicate = ids.ne("") & ids.duplicated(keep=False)` — 인덱스 3,7이 중복. 빈 주문 번호는 누락으로 별도 처리.
- 원본 보존(60p): 첫 주문 번호 00123, 수량 3.0, 빈 값, 메모 NA를 기본 읽기와 비교합니다. 혼합형 열의 자동 추론 결과는 강의안의 단일 예시와 다를 수 있습니다.
- 다중 집계(73p)는 정상인 처음 3행으로 시작하여 amount를 생성한 후 groupby/agg. 전체 데이터 집계는 모든 검증을 통과한 행만 사용합니다.
- merge(74p)는 같은 파일에서 상품 기준표를 만들어 사용합니다. 아래 예제에서는 의도적으로 P03 상품 정보를 제외합니다.
```python
orders = raw.iloc[:3][["order_id", "product_id", "quantity"]].copy()
products = raw.iloc[:2][["product_id", "product", "price"]].copy()
result = orders.merge(products, on="product_id", how="left",
                      validate="many_to_one", indicator=True)
```
- concat(75p)은 별도 파일을 미리 제공하지 않고, 아래처럼 원본을 두 파일로 나눈 뒤 강의안의 glob/concat을 실행합니다.
```python
from pathlib import Path
Path("data").mkdir(exist_ok=True)
raw.iloc[:3].to_csv("data/orders_01.csv", index=False)
raw.iloc[3:6].to_csv("data/orders_02.csv", index=False)
```
- 열 관리(76,82p)는 raw.copy()로 실습하고 memo 삭제, price → unit_price 변경, 열 순서 변경 등을 수행합니다.

## Chapter 6 — 종합 프로젝트 (84~93p)
- `data/orders.csv`: 기본 주문 9건. 정상 6건, 오류 3건, 정상 수량 합계 10, 총매출 915000원. USB Cable 가격 0 허용.
- `data/test_orders.csv`: 확장 검증 25건. 형식/범위/누락/중복/공백/앞자리 0을 테스트합니다.
- 이 폴더에서 uv 프로젝트와 utils/, tests/, main.py, output/ 등을 교육생이 직접 구성합니다. 예: `uv init --python 3.12`, `uv add --dev ruff pytest`, `uv run pytest`, `uv run ruff check .`.
- 표준 라이브러리 방식과 Pandas 방식은 각각 output_standard/, output_pandas/에 저장하고 JSON 집계 내용과 CSV 행을 비교합니다. Pandas 구현 시 `uv add pandas==2.2.3`을 추가합니다. 로그의 시각은 서로 달라도 정상입니다.
- 빈 CSV, 필수 헤더 누락, 중복 헤더 등 구조 오류 파일은 기본 파일의 복사본을 수정하여 직접 생성합니다.

※ 제공 파일은 모두 교육용 가상 데이터입니다. 파일 읽기부터 쓰기까지 설명할 수 있도록 구성했으며, 슬라이드의 모든 숫자와 파일명을 그대로 재현하는 패키지는 아닙니다.
