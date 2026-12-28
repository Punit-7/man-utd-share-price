-- One row per trading day: average AI tone of that day's headlines and the move.
select
    h.reaction_date,
    count(*) as headlines,
    avg(o.score) as avg_tone,
    max(h.abnormal_return) as abnormal_return
from {{ ref('fct_headline_day') }} as h
join {{ source('ai', 'llm_outputs') }} as o
    on o.article_id = h.article_id
   and o.task = 'tone'
   -- one model and prompt version, so a later v2 never mixes with v1
   and o.model = 'llama3.2:3b'
   and o.prompt_version = 'v1'
group by h.reaction_date
