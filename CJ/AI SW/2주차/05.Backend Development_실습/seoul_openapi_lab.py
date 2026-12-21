"""
서울 열린데이터광장 Open API 실습 정답 코드

준비:
    uv add requests pandas python-dotenv
    .env 파일에  SEOUL_API_KEY=발급받은키  (없으면 sample 키로 동작)
    .gitignore에 .env 추가

URL 규칙:
    http://openapi.seoul.go.kr:8088/{KEY}/{TYPE}/{SERVICE}/{START}/{END}/{추가인자...}
    예) .../sample/json/CardSubwayStatsNew/1/5/20220301
"""
import logging
import os
import time
from datetime import date, timedelta
import xml.etree.ElementTree as ET

import pandas as pd
import requests
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("SEOUL_API_KEY", "sample")
BASE = "http://openapi.seoul.go.kr:8088"
PAGE_SIZE = 5 if API_KEY == "sample" else 1000   # sample 키는 5건까지만
TIMEOUT = 10

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")


class SeoulAPIError(Exception):
    """HTTP는 200인데 본문의 RESULT.CODE가 정상이 아닌 경우"""


def build_url(service: str, start: int, end: int, *args, fmt: str = "json") -> str:
    parts = [BASE, API_KEY, fmt, service, str(start), str(end), *map(str, args)]
    return "/".join(parts)


def mask(url: str) -> str:
    """로그에 키가 그대로 남지 않게 가린다."""
    return url.replace(API_KEY, "****") if API_KEY != "sample" else url


# ── STEP 3. 한 페이지 호출 + 본문 결과 코드 확인 ───────────────
def fetch_page(service: str, start: int, end: int, *args) -> dict:
    url = build_url(service, start, end, *args)
    r = requests.get(url, timeout=TIMEOUT)
    logging.info("GET %s -> HTTP %s", mask(url), r.status_code)
    r.raise_for_status()                       # 1차: HTTP 상태
    body = r.json()

    # 2차: 본문 결과 코드. 정상이면 {"서비스명": {"list_total_count", "RESULT", "row"}}
    #      오류면 서비스명 없이 {"RESULT": {"CODE", "MESSAGE"}}만 오는 경우가 많다.
    block = body.get(service, body)
    result = block.get("RESULT", {})
    code, msg = result.get("CODE", "?"), result.get("MESSAGE", "")
    if code == "INFO-200":                     # 해당 데이터 없음 → 오류가 아니라 빈 결과
        return {"total": 0, "rows": []}
    if code != "INFO-000":
        raise SeoulAPIError(f"{code} {msg}")
    return {"total": int(block.get("list_total_count", 0)), "rows": block.get("row", [])}


# ── STEP 4. 페이지네이션: 1,000건씩 나눠 끝까지 ─────────────────
def fetch_all(service: str, *args, max_rows: int | None = None) -> pd.DataFrame:
    first = fetch_page(service, 1, PAGE_SIZE, *args)
    total, rows = first["total"], list(first["rows"])
    if API_KEY == "sample":                    # sample 키로는 첫 페이지만 가능
        logging.warning("sample 키: 전체 %s건 중 %s건만 조회", total, len(rows))
        return pd.DataFrame(rows)
    limit = min(total, max_rows) if max_rows else total
    start = PAGE_SIZE + 1
    while start <= limit:
        end = min(start + PAGE_SIZE - 1, limit)
        rows += fetch_page(service, start, end, *args)["rows"]
        start = end + 1
        time.sleep(0.2)
    logging.info("%s: 전체 %s건 중 %s건 수집", service, total, len(rows))
    return pd.DataFrame(rows)


# ── STEP 6. 날짜 범위를 나눠 호출 ───────────────────────────────
def fetch_by_dates(service: str, start_day: date, end_day: date) -> pd.DataFrame:
    frames, failed = [], []
    d = start_day
    while d <= end_day:
        ymd = d.strftime("%Y%m%d")
        try:
            df = fetch_all(service, ymd)
            if df.empty:
                logging.info("%s: 데이터 없음(아직 미적재일 수 있음)", ymd)
            frames.append(df)
        except (SeoulAPIError, requests.RequestException) as e:
            logging.warning("%s 실패: %s", ymd, e)
            failed.append(ymd)                 # 실패한 날짜는 모아 두었다가 재시도
        d += timedelta(days=1)
    if failed:
        logging.warning("재시도 필요 날짜: %s", failed)
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()


# ── STEP 5. XML로 받아 JSON 결과와 비교 ─────────────────────────
def fetch_xml_rows(service: str, start: int, end: int, *args) -> pd.DataFrame:
    r = requests.get(build_url(service, start, end, *args, fmt="xml"), timeout=TIMEOUT)
    r.raise_for_status()
    root = ET.fromstring(r.content)
    code = root.findtext(".//RESULT/CODE") or root.findtext(".//CODE")
    if code not in ("INFO-000", None):
        raise SeoulAPIError(code)
    rows = [{child.tag: child.text for child in row} for row in root.iter("row")]
    return pd.DataFrame(rows)


if __name__ == "__main__":
    SERVICE = "CardSubwayStatsNew"             # 서울시 지하철 호선별 역별 승하차 인원 (일별)

    page = fetch_page(SERVICE, 1, 5, "20220301")
    print("전체 건수:", page["total"])
    print(pd.DataFrame(page["rows"]).head())

    xml_df = fetch_xml_rows(SERVICE, 1, 5, "20220301")
    print("\nXML 결과 열:", list(xml_df.columns))
    print("JSON과 값이 같은가:", pd.DataFrame(page["rows"]).astype(str).equals(xml_df.astype(str)))

    df = fetch_by_dates(SERVICE, date(2022, 3, 1), date(2022, 3, 3))
    df.to_csv("subway_202203.csv", index=False, encoding="utf-8-sig")
    print("\n저장:", len(df), "행")

    try:
        fetch_page("NoSuchService", 1, 5)
    except SeoulAPIError as e:
        print("\n[일부러 틀린 서비스명]", e)
