select
    county,
    zip,
    property_type,
    sale_month,
    count(*)                                                     as sales_count,
    percentile_cont(0.5) within group (order by sale_price)     as median_price,
    percentile_cont(0.5) within group (order by price_per_sqft) as median_price_per_sqft,
    round(avg(sale_price))                                       as avg_price
from {{ ref('fct_sales') }}
where zip is not null
  and zip <> ''
group by 1, 2, 3, 4