"""Data checks. Each function returns (good_rows, rejected_rows)."""

import pandas as pd


def split_rejects(df, rules, source):
    """Apply rules in order. A row fails on the first rule it breaks."""
    reason = pd.Series(None, index=df.index, dtype="object")
    for name, broken in rules.items():
        reason = reason.mask(broken & reason.isna(), name)
    bad = reason.notna()
    rejects = pd.DataFrame(
        {
            "source": source,
            "reason": reason[bad],
            "row_data": [row.to_json() for _, row in df[bad].astype(str).iterrows()],
        },
        index=df.index[bad],
    )
    return df[~bad].copy(), rejects


def tidy_matches(raw):
    df = raw.rename(
        columns={
            "Date": "match_date",
            "Time": "kickoff",
            "HomeTeam": "home_team",
            "AwayTeam": "away_team",
            "FTHG": "home_goals",
            "FTAG": "away_goals",
            "FTR": "full_time_result",
            "B365H": "odds_home",
            "B365D": "odds_draw",
            "B365A": "odds_away",
        }
    )
    df["match_date"] = pd.to_datetime(
        df["match_date"], format="mixed", dayfirst=True, errors="coerce"
    ).dt.date
    return df


def check_matches(df):
    goals_ok = df["home_goals"].between(0, 15) & df["away_goals"].between(0, 15)
    expected = pd.Series("D", index=df.index)
    expected = expected.mask(df["home_goals"] > df["away_goals"], "H")
    expected = expected.mask(df["home_goals"] < df["away_goals"], "A")
    rules = {
        "missing date": df["match_date"].isna(),
        "missing team": df["home_team"].isna() | df["away_team"].isna(),
        "goals missing or out of range": ~goals_ok,
        "result does not match score": df["full_time_result"] != expected,
        "duplicate match": df.duplicated(["match_date", "home_team", "away_team"]),
    }
    good, rejects = split_rejects(df, rules, "matches")
    good[["home_goals", "away_goals"]] = good[["home_goals", "away_goals"]].astype(int)
    return good, rejects


def tidy_prices(raw):
    df = raw.rename(
        columns={
            "Date": "trade_date",
            "Open": "open",
            "High": "high",
            "Low": "low",
            "Close": "close",
            "Adj Close": "adj_close",
            "Volume": "volume",
        }
    )
    df["trade_date"] = pd.to_datetime(df["trade_date"]).dt.date
    return df


def check_prices(df):
    rules = {
        "missing close": df["close"].isna() | df["adj_close"].isna(),
        "price not positive": (df["close"] <= 0) | (df["adj_close"] <= 0),
        "high below low": df["high"] < df["low"],
        "negative volume": df["volume"] < 0,
        "duplicate day": df.duplicated(["trade_date", "ticker"]),
    }
    return split_rejects(df, rules, "prices")


def tidy_headlines(raw):
    df = raw.copy()
    df["published_at"] = pd.to_datetime(df["published_at"], utc=True)
    df["trail_text"] = df["trail_text"].str.replace(r"<[^>]+>", "", regex=True)
    return df


def check_headlines(df):
    rules = {
        "missing headline": df["headline"].fillna("").str.strip() == "",
        "duplicate article": df.duplicated(["article_id"]),
    }
    return split_rejects(df, rules, "headlines")
