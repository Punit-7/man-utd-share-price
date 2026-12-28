select
    trade_date,
    case ticker when 'MANU' then 'manu' when '^GSPC' then 'sp500' end as series,
    adj_close,
    volume
from {{ source('raw', 'prices') }}