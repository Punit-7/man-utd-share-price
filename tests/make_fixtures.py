"""Cut a small slice of the raw data for CI. Run once, then commit tests/fixtures/."""

from pathlib import Path

import pandas as pd

OUT = Path("tests/fixtures")
OUT.mkdir(parents=True, exist_ok=True)

matches = pd.read_csv("data/raw/matches.csv")
matches[matches["season"].astype(str) == "2324"].to_csv(
    OUT / "matches.csv", index=False
)

prices = pd.read_csv("data/raw/prices.csv", parse_dates=["Date"])
in_season = prices["Date"].between("2023-08-01", "2024-06-30")
prices[in_season].to_csv(OUT / "prices.csv", index=False)

headlines = pd.read_csv("data/raw/headlines.csv", parse_dates=["published_at"])
in_season = headlines["published_at"].between(
    "2023-08-01", "2024-06-30", inclusive="both"
)
headlines = headlines[in_season].copy()
# Guardian text is not ours to republish: keep the shape, replace the words.
headlines["headline"] = [f"Test headline {i}" for i in range(len(headlines))]
headlines["trail_text"] = "Test summary."
headlines["url"] = "https://example.com/article"
headlines["article_id"] = [
    f"test/{i}" for i in range(len(headlines))
]  # real IDs hold headline words
headlines.to_csv(OUT / "headlines.csv", index=False)
print("Fixtures written to", OUT)
