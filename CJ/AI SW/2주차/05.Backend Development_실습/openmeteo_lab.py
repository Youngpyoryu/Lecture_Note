"""
Open-Meteo 실습 정답 코드 (requests + pandas)

실행:
    uv add requests pandas
    uv run python openmeteo_lab.py

데이터 출처: Open-Meteo.com (CC BY 4.0) — 결과물을 공유할 때 출처를 함께 적으세요.
"""
import json
import logging
import time

import pandas as pd
import requests

FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
TIMEOUT = 10  # 초

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)

# WMO 날씨 코드 (자주 나오는 것만)
WEATHER_CODE = {
    0: "맑음", 1: "대체로 맑음", 2: "구름 조금", 3: "흐림",
    45: "안개", 48: "서리 안개",
    51: "약한 이슬비", 53: "이슬비", 55: "강한 이슬비",
    61: "약한 비", 63: "비", 65: "강한 비",
    71: "약한 눈", 73: "눈", 75: "강한 눈",
    80: "약한 소나기", 81: "소나기", 82: "강한 소나기",
    95: "뇌우",
}


# ── STEP 3. 기본 호출 ────────────────────────────────────────────
def get_json(url: str, params: dict) -> dict:
    """GET 요청을 보내고 JSON을 돌려준다. 실패하면 원인을 알 수 있는 예외를 낸다."""
    try:
        r = requests.get(url, params=params, timeout=TIMEOUT)
    except requests.exceptions.Timeout:
        raise RuntimeError(f"응답 시간 초과({TIMEOUT}초)") from None
    except requests.exceptions.ConnectionError:
        raise RuntimeError("서버에 연결할 수 없음(네트워크 확인)") from None

    logging.info("GET %s -> %s", r.url, r.status_code)

    if r.status_code == 400:
        # Open-Meteo는 잘못된 파라미터에 {"error": true, "reason": "..."}를 돌려준다
        raise ValueError(f"요청 파라미터 오류: {r.json().get('reason')}")
    if r.status_code == 429:
        raise RuntimeError("호출 한도 초과(429). 잠시 후 다시 시도하세요.")
    r.raise_for_status()  # 그 밖의 4xx/5xx

    try:
        return r.json()
    except requests.exceptions.JSONDecodeError:
        raise ValueError("응답이 JSON 형식이 아님") from None


# ── STEP 4. 현재 날씨 ────────────────────────────────────────────
def current_weather(lat: float, lon: float) -> dict:
    data = get_json(FORECAST_URL, {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code",
        "timezone": "Asia/Seoul",
    })
    cur, unit = data["current"], data["current_units"]
    return {
        "시각": cur["time"],
        "기온": f'{cur["temperature_2m"]}{unit["temperature_2m"]}',
        "습도": f'{cur["relative_humidity_2m"]}{unit["relative_humidity_2m"]}',
        "풍속": f'{cur["wind_speed_10m"]}{unit["wind_speed_10m"]}',
        "날씨": WEATHER_CODE.get(cur["weather_code"], f'코드 {cur["weather_code"]}'),
    }


# ── STEP 5~6. 시간별 예보 → DataFrame ────────────────────────────
def hourly_forecast(lat: float, lon: float, days: int = 3) -> pd.DataFrame:
    data = get_json(FORECAST_URL, {
        "latitude": lat,
        "longitude": lon,
        "hourly": "temperature_2m,precipitation_probability,precipitation,weather_code",
        "timezone": "Asia/Seoul",
        "forecast_days": days,
    })
    df = pd.DataFrame(data["hourly"])           # {"time": [...], "temperature_2m": [...]} → 표
    df["time"] = pd.to_datetime(df["time"])
    df["날씨"] = df["weather_code"].map(WEATHER_CODE).fillna("기타")
    return df


def daily_summary(df: pd.DataFrame) -> pd.DataFrame:
    """시간별 표를 날짜별로 집계한다(daily 파라미터 없이 직접 계산)."""
    out = (
        df.groupby(df["time"].dt.date)
        .agg(최저기온=("temperature_2m", "min"),
             최고기온=("temperature_2m", "max"),
             강수합계=("precipitation", "sum"),
             최대강수확률=("precipitation_probability", "max"))
        .round(1)
    )
    out.index.name = "날짜"
    return out


# ── STEP 8. 도시 이름 → 좌표 ─────────────────────────────────────
def geocode(name: str) -> dict:
    data = get_json(GEOCODING_URL, {"name": name, "count": 1, "language": "ko", "countryCode": "KR"})
    results = data.get("results")
    if not results:                       # 검색 결과가 없으면 "results" 키 자체가 없다
        raise LookupError(f"'{name}' 위치를 찾지 못함")
    top = results[0]
    return {"도시": top["name"], "lat": top["latitude"], "lon": top["longitude"]}


# ── STEP 9. 여러 도시 비교 (호출 간격 두기) ─────────────────────
def compare_cities(names: list[str]) -> pd.DataFrame:
    rows = []
    for name in names:
        try:
            loc = geocode(name)
            now = current_weather(loc["lat"], loc["lon"])
            rows.append({"도시": loc["도시"], **now})
        except (LookupError, ValueError, RuntimeError) as e:
            logging.warning("%s 건너뜀: %s", name, e)   # 한 도시 실패가 전체를 멈추지 않게
        time.sleep(0.5)                                  # 공용 무료 API 예의: 연속 호출 간격
    return pd.DataFrame(rows)


if __name__ == "__main__":
    SEOUL = (37.5665, 126.9780)

    print("\n[현재 날씨 - 서울]")
    print(current_weather(*SEOUL))

    hourly = hourly_forecast(*SEOUL, days=3)
    print("\n[시간별 예보 앞부분]")
    print(hourly.head())

    print("\n[비 올 가능성 60% 이상인 시간]")
    print(hourly.loc[hourly["precipitation_probability"] >= 60,
                     ["time", "temperature_2m", "precipitation_probability", "날씨"]])

    summary = daily_summary(hourly)
    print("\n[날짜별 요약]")
    print(summary)

    hourly.to_csv("seoul_hourly.csv", index=False, encoding="utf-8-sig")
    summary.rename(index=str).to_json("seoul_daily.json", orient="index", force_ascii=False, indent=2)

    print("\n[도시 비교]")
    print(compare_cities(["Seoul", "Busan", "Jeju", "없는도시123"]))

    print("\n[일부러 틀린 변수명 → 400 확인]")
    try:
        get_json(FORECAST_URL, {"latitude": 37.57, "longitude": 126.98, "hourly": "temperature"})
    except ValueError as e:
        print(e)
