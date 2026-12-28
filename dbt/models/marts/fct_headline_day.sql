-- Each headline, matched to the trading day whose close first comes after it.
-- NYSE closes at 16:00 New York time.
with headlines as (
    select * from {{ ref('stg_headlines') }}
),

days as (
    select trade_date, abnormal_return from {{ ref('int_daily_returns') }}
),

matched as (
    select
        h.article_id,
        min(d.trade_date) as reaction_date
    from headlines as h
    join days as d
        on d.trade_date > h.published_ny::date
        or (d.trade_date = h.published_ny::date and h.published_ny::time < time '16:00')
    group by h.article_id
)

select
    h.article_id,
    h.published_at,
    h.headline,
    h.is_match_report,
    m.reaction_date,
    d.abnormal_return
from headlines as h
join matched as m on m.article_id = h.article_id
join days as d on d.trade_date = m.reaction_date