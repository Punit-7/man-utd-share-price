-- One row per United match, with the share price move on the next trading day.
with matches as (
    select * from {{ ref('stg_matches') }}
),

days as (
    select * from {{ ref('int_daily_returns') }}
),

reaction_day as (
    select
        m.match_id,
        min(d.trade_date) as reaction_date
    from matches as m
    join days as d
        on d.trade_date > m.match_date
    group by m.match_id
),

joined as (
    select
        m.*,
        r.reaction_date,
        r.reaction_date - m.match_date as days_until_reaction,
        d.manu_return,
        d.market_return,
        d.abnormal_return,
        -- 2 means two matches share one reaction day (for example Christmas)
        count(*) over (partition by r.reaction_date) as matches_in_window,
        -- bookmaker margin: the three 1/odds add up to a bit more than 1
        1 / m.odds_win + 1 / m.odds_draw + 1 / m.odds_loss as overround
    from matches as m
    join reaction_day as r on r.match_id = m.match_id
    join days as d on d.trade_date = r.reaction_date
)

select
    *,
    (1 / odds_win) / overround as win_prob,
    (1 / odds_draw) / overround as draw_prob,
    (3 * (1 / odds_win) + 1 * (1 / odds_draw)) / overround as expected_points,
    case result when 'W' then 3 when 'D' then 1 else 0 end as points,
    -- surprise = points won minus points the bookmaker expected
    case result when 'W' then 3 when 'D' then 1 else 0 end
        - (3 * (1 / odds_win) + 1 * (1 / odds_draw)) / overround as surprise
from joined