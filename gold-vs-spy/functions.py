import os
from pathlib import Path
import requests
from dotenv import load_dotenv
from statistics import mean, StatisticsError
from math import sqrt
from datetime import date, timedelta


def selloff_summary(gld_bars, spy_bars, threshold, near_high_pct, row_limit):
    gld_by_date = {bar["date"]: bar for bar in gld_bars}
    spy_by_date = {bar["date"]: bar for bar in spy_bars}
    dates = sorted(gld_by_date.keys() & spy_by_date.keys())

    rows = []
    gld_up_count = 0

    for previous, current in zip(dates, dates[1:]):
        spy_previous = spy_by_date[previous]["adjustedClose"]
        spy_current = spy_by_date[current]["adjustedClose"]
        spy_return = (spy_current / spy_previous - 1) * 100

        if spy_return >= -threshold:
            continue

        gld_bar = gld_by_date[current]
        gld_previous = gld_by_date[previous]["adjustedClose"]
        gld_return = (gld_bar["adjustedClose"] / gld_previous - 1) * 100

        if gld_return > 0:
            gld_up_count += 1

        distance_from_high = (1 - gld_bar["close"] / gld_bar["high"]) * 100
        rows.append((
            date.fromisoformat(current).strftime("%b %d"),
            f"{spy_return:+.2f}%",
            f"{gld_return:+.2f}%",
            return_tone(gld_return),
            "Yes" if distance_from_high <= near_high_pct else "No",
        ))

    return list(reversed(rows))[:row_limit], len(rows), gld_up_count


def return_tone(value):
    if value > 0:
        return "positive"
    if value < 0:
        return "negative"
    return ""


def rolling_correlation(gld_bars, spy_bars, window=30):
    gld = {bar["date"]: bar["adjustedClose"] for bar in gld_bars}
    spy = {bar["date"]: bar["adjustedClose"] for bar in spy_bars}
    dates = sorted(gld.keys() & spy.keys())

    gld_returns = []
    spy_returns = []

    for previous, current in zip(dates, dates[1:]):
        gld_returns.append(gld[current] / gld[previous] - 1)
        spy_returns.append(spy[current] / spy[previous] - 1)

    points = []
    for end in range(window, len(gld_returns) + 1):
        start = end - window
        value = pearson_correlation(
            gld_returns[start:end],
            spy_returns[start:end],
        )
        points.append((date.fromisoformat(dates[end]), value))

    if not points:
        return []

    cutoff = points[-1][0] - timedelta(days=183)
    return [(session, value) for session, value in points if session >= cutoff]


def pearson_correlation(x, y):
    x_mean = mean(x)
    y_mean = mean(y)
    x_centered = [value - x_mean for value in x]
    y_centered = [value - y_mean for value in y]

    x_sum_squares = sum(value ** 2 for value in x_centered)
    y_sum_squares = sum(value ** 2 for value in y_centered)

    if x_sum_squares == 0 or y_sum_squares == 0:
        return None

    cross_product = sum(a * b for a, b in zip(x_centered, y_centered))
    return cross_product / sqrt(x_sum_squares * y_sum_squares)


def normalize(prices):
    return [round(price / prices[0] * 100, 2) for price in prices]


load_dotenv(Path(__file__).with_name(".env"))

BASE_URL = "https://api.equibles.com/v1"


def call_ohlc(ticker: str) -> list[dict]:
    """Fetch daily OHLCV bars and adjusted closes, oldest first."""
    ticker = ticker.strip().upper()
    if not ticker:
        raise ValueError("Ticker is required")

    api_key = os.getenv("API_KEY")
    if not api_key:
        raise RuntimeError("Set EQUIBLES_API_KEY in .env")

    response = requests.get(
        f"{BASE_URL}/stocks/{ticker}/prices",
        headers={"Authorization": f"Bearer {api_key}"},
        params={"interval": "daily", "limit": 260},
        timeout=15,
    )
    response.raise_for_status()
    print(response.json()["data"])
    return sorted(response.json()["data"], key=lambda bar: bar["date"])


def latest_returns(gld_bars, spy_bars):
    gld_by_date = {bar["date"]: bar["adjustedClose"] for bar in gld_bars}
    spy_by_date = {bar["date"]: bar["adjustedClose"] for bar in spy_bars}

    common_dates = sorted(gld_by_date.keys() & spy_by_date.keys())
    if len(common_dates) < 2:
        raise ValueError("GLD and SPY need at least two shared trading dates")

    previous, latest = common_dates[-2:]
    gld_return = (gld_by_date[latest] / gld_by_date[previous] - 1) * 100
    spy_return = (spy_by_date[latest] / spy_by_date[previous] - 1) * 100

    return date.fromisoformat(latest), gld_return, spy_return
