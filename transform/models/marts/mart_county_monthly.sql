with sales as (
    select
        case county_no
            when '16' then 'Broward'
            when '23' then 'Miami-Dade'
            when '60' then 'Palm Beach'
        end                                                      as county,
        sale_month,
        count(*)                                                 as sales_count,
        percentile_cont(0.5) within group (order by sale_price) as median_price
    from {{ ref('fct_sales') }}
    group by 1, 2
)

select
    s.*,
    r.avg_rate_30yr
from sales s
left join {{ ref('stg_mortgage_rates') }} r
  on r.rate_month = s.sale_month