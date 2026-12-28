"""Task A: the AI reads each match report and says W, D or L for United."""

from typing import Literal

import pandas as pd
from llm import already_done, ask, engine, save
from pydantic import BaseModel

TASK = "match_result"
PROMPT_VERSION = "v1"
PROMPT = """You read the headline and summary of a football match report.
Decide the result for Manchester United.
Answer W if United won, D if it was a draw, L if United lost.
Answer U if the text does not make the result clear.

Headline: {headline}
Summary: {trail_text}"""


class Answer(BaseModel):
    result: Literal["W", "D", "L", "U"]


def main():
    # Only the text goes in. The true result is never read here.
    reports = pd.read_sql(
        "select article_id, headline, trail_text from intermediate.int_match_reports",
        engine,
    )
    done = already_done(TASK, PROMPT_VERSION)
    todo = reports[~reports["article_id"].isin(done)]
    print(f"{len(reports)} reports, {len(todo)} still to do")
    for i, row in enumerate(todo.itertuples(), start=1):
        prompt = PROMPT.format(headline=row.headline, trail_text=row.trail_text or "")
        raw, answer = ask(prompt, Answer)
        save(
            row.article_id,
            TASK,
            PROMPT_VERSION,
            prompt,
            raw,
            label=answer.result if answer else None,
        )
        if i % 25 == 0:
            print(f"{i}/{len(todo)}")


if __name__ == "__main__":
    main()
