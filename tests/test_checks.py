import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).parents[1] / "ingest"))
import checks


def test_bad_score_is_rejected():
    df = pd.DataFrame(
        {
            "match_date": ["2024-03-02", "2024-03-03"],
            "home_team": ["Man United", "Chelsea"],
            "away_team": ["Everton", "Man United"],
            "home_goals": [2, 1],
            "away_goals": [0, 1],
            "full_time_result": ["H", "H"],  # second row says home win, score says draw
        }
    )
    good, rejects = checks.check_matches(df)
    assert len(good) == 1
    assert rejects["reason"].tolist() == ["result does not match score"]


def test_duplicate_price_day_is_rejected():
    df = pd.DataFrame(
        {
            "trade_date": ["2024-03-04", "2024-03-04"],
            "ticker": ["MANU", "MANU"],
            "high": [17.0, 17.0],
            "low": [16.0, 16.0],
            "close": [16.5, 16.5],
            "adj_close": [16.5, 16.5],
            "volume": [1000, 1000],
        }
    )
    good, rejects = checks.check_prices(df)
    assert len(good) == 1
    assert rejects["reason"].tolist() == ["duplicate day"]


def test_two_digit_and_four_digit_years_both_parse():
    raw = pd.DataFrame({"Date": ["18/08/12", "18/08/2024"], "HomeTeam": ["a", "b"]})
    dates = checks.tidy_matches(raw)["match_date"].astype(str).tolist()
    assert dates == ["2012-08-18", "2024-08-18"]
