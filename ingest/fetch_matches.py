"""Download Premier League results and odds from football-data.co.uk."""

from pathlib import Path

import pandas as pd

URL = "https://www.football-data.co.uk/mmz4281/{code}/E0.csv"
OUT = Path("data/raw/matches.csv")
KEEP = [
    "Date",
    "Time",
    "HomeTeam",
    "AwayTeam",
    "FTHG",
    "FTAG",
    "FTR",
    "B365H",
    "B365D",
    "B365A",
]


def season_code(start_year):
    """2012 -> '1213', 2026 -> '2627'."""
    return f"{start_year % 100:02d}{(start_year + 1) % 100:02d}"


def main(first=2012, last=2026):
    frames = []
    for year in range(first, last + 1):
        code = season_code(year)
        df = pd.read_csv(URL.format(code=code), encoding="latin-1")
        df = df.reindex(columns=KEEP)
        df.insert(0, "season", code)
        frames.append(df)
        print(f"{code}: {len(df)} rows")
    matches = pd.concat(frames, ignore_index=True)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    matches.to_csv(OUT, index=False)
    print(f"Saved {len(matches)} rows to {OUT}")


if __name__ == "__main__":
    main()
