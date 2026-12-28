"""Read raw CSVs, check them, and load them into PostgreSQL."""

import argparse

import checks
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()
engine = create_engine(
    "postgresql+psycopg://"
)  # connection details come from PG* variables

JOBS = [
    ("matches.csv", checks.tidy_matches, checks.check_matches, "matches"),
    ("prices.csv", checks.tidy_prices, checks.check_prices, "prices"),
    ("headlines.csv", checks.tidy_headlines, checks.check_headlines, "headlines"),
]

COLUMNS = {
    "matches": [
        "season",
        "match_date",
        "kickoff",
        "home_team",
        "away_team",
        "home_goals",
        "away_goals",
        "full_time_result",
        "odds_home",
        "odds_draw",
        "odds_away",
    ],
    "prices": [
        "trade_date",
        "ticker",
        "open",
        "high",
        "low",
        "close",
        "adj_close",
        "volume",
    ],
    "headlines": [
        "article_id",
        "published_at",
        "headline",
        "trail_text",
        "is_match_report",
        "url",
    ],
}


def main(data_dir):
    for file_name, tidy, check, table in JOBS:
        raw = pd.read_csv(f"{data_dir}/{file_name}")
        good, rejects = check(tidy(raw))
        good = good[COLUMNS[table]]
        with engine.begin() as conn:  # one transaction per table
            conn.execute(text(f"truncate table raw.{table}"))
            conn.execute(
                text("delete from raw.rejects where source = :s"), {"s": table}
            )
            good.to_sql(table, conn, schema="raw", if_exists="append", index=False)
            rejects.to_sql(
                "rejects", conn, schema="raw", if_exists="append", index=False
            )
        print(f"{table}: read {len(raw)}, loaded {len(good)}, rejected {len(rejects)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", default="data/raw")
    main(parser.parse_args().data_dir)
