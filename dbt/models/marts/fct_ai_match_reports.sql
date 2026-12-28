-- The AI's reading of each match report next to the true result.
select
    r.article_id,
    r.season,
    r.match_date,
    r.opponent,
    r.headline,
    r.trail_text,
    r.result as true_result,
    o.label as ai_result,
    o.model,
    o.prompt_version,
    case when r.season < '1718' then 'dev' else 'test' end as split
from {{ ref('int_match_reports') }} as r
join {{ source('ai', 'llm_outputs') }} as o
    on o.article_id = r.article_id
   and o.task = 'match_result'
   -- one model and prompt version, so a later v2 never mixes with v1
   and o.model = 'llama3.2:3b'
   and o.prompt_version = 'v1'
