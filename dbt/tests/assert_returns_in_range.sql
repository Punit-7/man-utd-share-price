-- A daily move bigger than 60% up or down is almost surely a data error.
select trade_date, manu_return
from {{ ref('int_daily_returns') }}
where abs(manu_return) > 0.6