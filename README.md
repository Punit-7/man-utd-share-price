# Do Manchester United's results move its share price?

**Live app:** https://man-utd-share-price.streamlit.app/ · **Power BI report:** [PDF](powerbi/powerbi_report.pdf) · **Notebook:** [docs/eda.html](docs/eda.html) (served at https://punit-7.github.io/man-utd-share-price/eda.html)

I linked every Premier League match from August 2012 to December 2026 (550 matches) to the next
trading day's move in Manchester United plc's shares (NYSE: MANU), net of the S&P 500.
Six matches share a reaction day with another match, so the findings use the other 544.

## Findings
1. After a loss, the share moved -0.44% vs the market on average (95% CI -0.84% to -0.10%, n = 140).
2. After a win: -0.02% (95% CI -0.30% to +0.24%, n = 275). Welch t-test, loss vs win: p = 0.076.
   One day drives part of the loss result: without the -17.8% day after Arsenal (3 Sep 2023),
   losses average -0.32% and p rises to 0.14. This is an association, not proof of cause.
3. A local AI model (Llama 3.2 3B) read the result correctly from 353 of 369 Guardian
   match reports in the test seasons (keyword rules: 245 of 369). Headline tone matched the share
   move's direction on 47.0% of 362 days (VADER: 48.2%; coin flip: 50%).

## Where the AI is wrong
- 10 of 14 mistakes: draws read as losses, mostly headlines about a late equaliser.
- 3 of 14 mistakes: wins read as losses, where the headline dwells on the opponent
  (a referee row, a red card, a winning run ending).
- 1 of 14 mistakes: a draw read as a win, where United scored a late equaliser.
- One more test "mistake" is a label error, not a model error: a report linked to the wrong match.

## How it works
Python fetch (yfinance, football-data.co.uk, Guardian API) → checks with a rejects
table → PostgreSQL → dbt (staging, intermediate, marts; 19 tests) → Jupyter EDA →
Ollama AI tasks stored with prompt and model → Streamlit app (`app/streamlit_app.py`).
`.github/workflows/ci.yml` runs pytest and `dbt build` on every push.
`.github/workflows/refresh.yml` refreshes the hosted (Neon) database on weekdays.

## Run it yourself
See `.env.example`, then: fetch → `python ingest/load.py` → `dbt build` →
`streamlit run app/streamlit_app.py` (database login in `.streamlit/secrets.toml`).

## Limits
- Premier League matches only. Cup and European matches are not included.
- The reaction day is always the first trading day after the match. A few matches end before
  the New York close, so their same-day move is missed.
- Match reports are linked to matches by date only, and most reports state the score,
  so the AI's 96% shows it can read a result, not work one out.
- One news source (the Guardian) and a simple market adjustment, not a full market model.

## Licence
MIT. Data belongs to its sources. Guardian article text is not republished.
