select
    date_trunc('month', obs_date)::date   as rate_month,
    round(avg(rate_30yr), 2)              as avg_rate_30yr
from {{ source('raw', 'mortgage_rates') }}
group by 1