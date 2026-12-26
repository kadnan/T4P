# Gold vs. SPY

When U.S. stocks fall sharply, does gold usually go up? Gold vs. SPY is a small Flask dashboard that uses Equibles market data to compare GLD, a fund that tracks gold, with SPY, a fund that tracks the S&P 500.

Read the project write-up, [Does Gold Hold Up When Stocks Sell Off? A Python Dashboard with Equibles](https://blog.adnansiddiqi.me/does-gold-hold-up-when-stocks-sell-off-a-python-dashboard-with-equibles/), part of my [Trading for Programmers series](https://blog.adnansiddiqi.me/tag/t4p/).

## What the dashboard shows

- **Daily returns** for GLD and SPY on the most recent trading date with data for both funds.
- **Rolling correlation** between their daily returns over 30 trading sessions, plotted across roughly six months.
- **Gold on selloff days**, including how often GLD rose when SPY fell more than 1.5% and what happened on the three most recent qualifying days.
- **GLD near high**, which flags sessions when GLD closed within 0.5% of its daily high.

In the Dec 23, 2026 snapshot, GLD rose on **5 of 15** SPY selloff days in the available history.

## Run locally

1. From the project directory, install the dependencies.

   ```bash
   python -m pip install flask requests python-dotenv
   ```

2. Create a `.env` file next to `app.py` and add your API key. Keep this file out of version control.

   ```dotenv
   API_KEY=your_api_key_here
   ```

3. Start Flask.

   ```bash
   python -m flask --app app run --debug --port 5050
   ```

4. Open [http://127.0.0.1:5050](http://127.0.0.1:5050).

## How it works

The app fetches daily price bars for GLD and SPY, matches them by trading date, and calculates daily returns from adjusted closing prices. The rolling correlation and selloff counts use those returns. The near-high check compares GLD’s close with its high for the same session.

Flask and Jinja render the dashboard, Bootstrap handles the layout, and Chart.js plots the correlation. The historical bars come from the [Equibles Price API](https://equibles.com/docs/api/endpoints/prices).

## About Equibles

Equibles also offers ETF and options data, company financials, SEC filings, and earnings call transcripts. I’m planning to explore those transcripts in a follow-up project that compares what management says from one quarter to the next.

If you’d like to try the API for your own project, [check out Equibles](https://equibles.com/?ref=ADNAN10). This is an affiliate link. You will get 10% OFF if you use this link and I may earn a commission if you make a purchase through it.