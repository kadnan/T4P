from flask import Flask, render_template
from functions import *
app = Flask(__name__)

CORRELATION_WINDOW = 30
CORRELATION_MONTHS = 6  # The rolling helper shows roughly six months.
SELLOFF_THRESHOLD = 1.5
NEAR_HIGH_PCT = 0.5
SELLOFF_ROW_LIMIT = 3

@app.get("/")
def dashboard():
    gld_bars = call_ohlc("GLD")
    spy_bars = call_ohlc("SPY")
    session, gld_return, spy_return = latest_returns(gld_bars, spy_bars)

    points = rolling_correlation(gld_bars, spy_bars, window=CORRELATION_WINDOW)
    correlation = [value for _, value in points]

    correlation_labels = [""] * len(points)
    if points:
        correlation_labels[0] = points[0][0].strftime("%b")
        correlation_labels[-1] = points[-1][0].strftime("%b")

    latest_correlation = correlation[-1] if correlation else None
    correlation_display = (
        f"{latest_correlation:.2f}".replace("-", "−")
        if latest_correlation is not None
        else "—"
    )

    selloff_days, selloff_count, gld_up_count = selloff_summary(
        gld_bars,
        spy_bars,
        threshold=SELLOFF_THRESHOLD,
        near_high_pct=NEAR_HIGH_PCT,
        row_limit=SELLOFF_ROW_LIMIT,
    )

    return render_template(
        "dashboard.html",
        session_date=session.strftime("%b %d, %Y"),
        divergence_flagged=spy_return < -SELLOFF_THRESHOLD and gld_return > 0,
        metrics=[
            ("SPY return", f"{spy_return:+.2f}%", return_tone(spy_return)),
            ("GLD return", f"{gld_return:+.2f}%", return_tone(gld_return)),
            (f"{CORRELATION_WINDOW}-session correlation", correlation_display, ""),
        ],
        correlation=correlation,
        correlation_labels=correlation_labels,
        correlation_window=CORRELATION_WINDOW,
        correlation_months=CORRELATION_MONTHS,
        selloff_threshold=SELLOFF_THRESHOLD,
        selloff_days=selloff_days,
        selloff_count=selloff_count,
        gld_up_count=gld_up_count,
        gld_up_percent=100 * gld_up_count / selloff_count if selloff_count else None,
    )

if __name__ == "__main__":
    app.run(debug=True)