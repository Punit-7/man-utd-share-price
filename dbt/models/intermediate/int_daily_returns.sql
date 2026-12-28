-- One row per trading day: United's return, the market's return, and the gap.
with returns as (
    select
        trade_date,
        series,
        adj_close / lag(adj_close) over (partition by series order by trade_date) - 1 as daily_return
    from {{ ref('stg_prices') }}
),

wide as (
    select
        trade_date,
        max(case when series = 'manu' then daily_return end) as manu_return,
        max(case when series = 'sp500' then daily_return end) as market_return
    from returns
    group by trade_date
)

select
    trade_date,
    manu_return,
    market_return,
    manu_return - market_return as abnormal_return
from wide
where manu_return is not null
  and market_return is not null