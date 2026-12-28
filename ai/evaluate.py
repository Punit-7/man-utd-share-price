"""Score both AI tasks against ground truth we already have. No hand labels."""

import pandas as pd
from llm import engine
from scipy.stats import spearmanr
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer


def keyword_result(text):
    """Baseline for Task A: simple word rules."""
    t = text.lower()
    if any(w in t for w in ["draw", "stalemate", "held by", "share the spoils"]):
        return "D"
    if any(w in t for w in ["beat", "win", "victory", "thrash", "sink", "edge past"]):
        return "W"
    if any(w in t for w in ["defeat", "lose", "lost", "beaten", "stun", "humiliat"]):
        return "L"
    return "U"


def task_a():
    df = pd.read_sql(
        "select * from marts.fct_ai_match_reports where split = 'test'", engine
    )
    df["text"] = df["headline"] + " " + df["trail_text"].fillna("")
    df["baseline"] = df["text"].map(keyword_result)
    n = len(df)
    ai_right = (df["ai_result"] == df["true_result"]).sum()
    base_right = (df["baseline"] == df["true_result"]).sum()
    print("Task A: read the result from the match report (test seasons only)")
    print(f"  AI:       {ai_right} of {n} correct ({ai_right / n:.1%})")
    print(f"  Keywords: {base_right} of {n} correct ({base_right / n:.1%})")
    print(f"  AI said 'unclear' on {(df['ai_result'] == 'U').sum()} reports")
    print(pd.crosstab(df["true_result"], df["ai_result"], margins=True))
    wrong = df[(df["ai_result"] != df["true_result"]) & (df["ai_result"] != "U")]
    wrong[["match_date", "opponent", "true_result", "ai_result", "headline"]].to_csv(
        "ai/task_a_errors.csv", index=False
    )
    print(f"  {len(wrong)} wrong answers saved to ai/task_a_errors.csv")


def task_b():
    day = pd.read_sql("select * from marts.fct_ai_headline_tone", engine)
    heads = pd.read_sql(
        "select reaction_date, headline from marts.fct_headline_day", engine
    )
    vader = SentimentIntensityAnalyzer()
    heads["vader"] = heads["headline"].map(
        lambda h: vader.polarity_scores(h)["compound"]
    )
    day = day.merge(
        heads.groupby("reaction_date", as_index=False)["vader"].mean(),
        on="reaction_date",
    )
    print("Task B: does headline tone line up with the share move?")
    for col in ["avg_tone", "vader"]:
        sub = day[day[col] != 0]
        hit = ((sub[col] > 0) == (sub["abnormal_return"] > 0)).mean()
        rho, p = spearmanr(day[col], day["abnormal_return"])
        print(
            f"  {col:9s} days={len(sub):5d}  same direction={hit:.1%}  "
            f"Spearman rho={rho:+.3f} (p={p:.3f})"
        )
    print("  A coin flip gets about 50% on direction.")


if __name__ == "__main__":
    task_a()
    task_b()
