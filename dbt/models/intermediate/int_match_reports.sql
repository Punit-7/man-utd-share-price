-- Guardian match reports joined to the United match they describe.
-- A report is published on match day or the day after (UK date).
select
    h.article_id,
    h.headline,
    h.trail_text,
    m.match_id,
    m.season,
    m.match_date,
    m.opponent,
    m.result
from {{ ref('stg_headlines') }} as h
join {{ ref('stg_matches') }} as m
    on h.published_uk_date between m.match_date and m.match_date + 1
where h.is_match_report