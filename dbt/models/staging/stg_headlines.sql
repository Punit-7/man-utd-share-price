select
    article_id,
    published_at,
    (published_at at time zone 'America/New_York') as published_ny,
    (published_at at time zone 'Europe/London')::date as published_uk_date,
    headline,
    trail_text,
    is_match_report,
    url
from {{ source('raw', 'headlines') }}