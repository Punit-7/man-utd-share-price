-- Every trading day, flagged if it follows a United match.
with reaction_days as (
    select
        reaction_date,
        count(*) as matches,
        -- keep the result only when one match explains the day
        case when count(*) = 1 then max(result) end as result
    from {{ ref('fct_match_reaction') }}
    group by reaction_date
)

select
    d.*,
    r.reaction_date is not null as is_reaction_day,
    coalesce(r.matches, 0) as matches,
    r.result
from {{ ref('int_daily_returns') }} as d
left join reaction_days as r
    on r.reaction_date = d.trade_date