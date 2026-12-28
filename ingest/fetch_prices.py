"""Download daily prices for Manchester United plc and the S&P 500."""

from pathlib import Path

import pandas as pd
import yfinance as yf

TICKERS = ["MANU", "^GSPC"]
START = "2012-08-01"
OUT = Path("data/raw/prices.csv")


def main():
    frames = []
    for ticker in TICKERS:
        df = yf.download(
            ticker,
            start=START,
            auto_adjust=False,
            progress=False,
            multi_level_index=False,
        )
        df = df.reset_index()
        df["ticker"] = ticker
        frames.append(df)
        print(f"{ticker}: {len(df)} rows, last date {df['Date'].max().date()}")
    prices = pd.concat(frames, ignore_index=True)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    prices.to_csv(OUT, index=False)
    print(f"Saved {len(prices)} rows to {OUT}")


if __name__ == "__main__":
    main()
