"""Task B: the AI rates how good each headline is for the club's share price."""

import argparse

import pandas as pd
from llm import already_done, ask, engine, save
from pydantic import BaseModel, Field

# Headlines from this date on are rated. Change it here, not on the command line,
# so the daily refresh on GitHub uses the same date as your run on your PC.
START_DATE = "2024-08-01"
TASK = "tone"
PROMPT_VERSION = "v1"
PROMPT = """You read one news headline about Manchester United.
Rate how good this news is for the share price of Manchester United plc,
the company listed on the New York Stock Exchange.
Use -2 (very bad), -1 (bad), 0 (no effect), 1 (good) or 2 (very good).

Headline: {headline}"""


class Rating(BaseModel):
    score: int = Field(ge=-2, le=2)


def main(since, limit, count_only):
    headlines = pd.read_sql(
        "select article_id, headline from staging.stg_headlines "
        "where published_at >= %(since)s order by published_at",
        engine,
        params={"since": f"{since} 00:00+00"},  # midnight UTC
    )
    done = already_done(TASK, PROMPT_VERSION)
    todo = headlines[~headlines["article_id"].isin(done)].head(limit)
    print(f"{len(todo)} headlines to rate, published since {since}")
    if count_only:
        return
    for i, row in enumerate(todo.itertuples(), start=1):
        prompt = PROMPT.format(headline=row.headline)
        raw, rating = ask(prompt, Rating)
        save(
            row.article_id,
            TASK,
            PROMPT_VERSION,
            prompt,
            raw,
            score=rating.score if rating else None,
        )
        if i % 50 == 0:
            print(f"{i}/{len(todo)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--since", default=START_DATE)
    parser.add_argument("--limit", type=int, default=100000)
    parser.add_argument("--count-only", action="store_true")
    args = parser.parse_args()
    main(args.since, args.limit, args.count_only)
