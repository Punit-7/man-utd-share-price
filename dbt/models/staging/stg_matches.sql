-- One row per Manchester United Premier League match, from United's side.
with united as (
    select *
    from {{ source('raw', 'matches') }}
    where 'Man United' in (home_team, away_team)
)

select
    md5(match_date::text || '|' || home_team || '|' || away_team) as match_id,
    season,
    match_date,
    case when home_team = 'Man United' then 'home' else 'away' end as venue,
    case when home_team = 'Man United' then away_team else home_team end as opponent,
    case when home_team = 'Man United' then home_goals else away_goals end as goals_for,
    case when home_team = 'Man United' then away_goals else home_goals end as goals_against,
    case
        when full_time_result = 'D' then 'D'
        when (full_time_result = 'H') = (home_team = 'Man United') then 'W'
        else 'L'
    end as result,
    case when home_team = 'Man United' then odds_home else odds_away end as odds_win,
    odds_draw,
    case when home_team = 'Man United' then odds_away else odds_home end as odds_loss
from united