from sympy import re
from typing import Any
from fastapi import FastAPI, HTTPException, Path, Query
import pandas as pd
import yfinance as yf

app = FastAPI()

@app.get("/stock_data/{ticker}")
def get_stock_data(
    ticker: str = Path(
        ...,
        min_length=1,
        max_length=15,
        pattern=r"^[a-zA-Z0-9.\-^=]+$",
        description="Stock ticker symbol (e.g., AAPL, RELIANCE.NS)"
    ),
    period: str = Query("7d", description="Data period (e.g., 1d, 5d, 7d, 1mo)"),
    interval: str = Query("1m", description="Data interval (e.g., 1m, 5m, 1h, 1d)")
    ):
    clean_ticker = ticker.strip().upper()

    try:
        # yf.Ticker().history() is cleaner for single tickers than yf.download()
        stock = yf.Ticker(clean_ticker)
        data = stock.history(period=period, interval=interval, auto_adjust=True)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Upstream data fetch failed: {str(e)}")

    if data.empty:
        raise HTTPException(status_code=404, detail=f"No data found for {clean_ticker}")

    data = data.reset_index()

    # Cast to object so None isn't coerced back into float('nan')
    data = data.astype(object).where(pd.notnull(data), None)

    return {
        "ticker": clean_ticker,
        "period": period,
        "interval": interval,
        "count": len(data),
        "records": data.to_dict(orient="records"),
    }

