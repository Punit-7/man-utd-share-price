-- Fails if any reaction day is on or before the match day.
select match_id, match_date, reaction_date
from {{ ref('fct_match_reaction') }}
where reaction_date <= match_date