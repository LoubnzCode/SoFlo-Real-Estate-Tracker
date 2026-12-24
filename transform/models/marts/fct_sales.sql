with sales as (
    select * from {{ ref('stg_sales') }}
    where is_qualified
      and not is_multi_parcel
      and sale_price >= {{ var('min_sale_price') }}
),

parcels as (
    select * from {{ ref('stg_parcels') }}
)

select
    s.county_no,
    case s.county_no
        when '16' then 'Broward'
        when '23' then 'Miami-Dade'
        when '60' then 'Palm Beach'
    end as county,
    s.parcel_id,
    s.sale_month_start as sale_month,
    s.sale_price,
    p.address,
    p.city,
    p.zip,
    p.living_sqft,
    p.year_built,
    p.is_homestead,
    case
        when p.living_sqft > 0 then round(s.sale_price / p.living_sqft, 2)
    end as price_per_sqft,
    case
        when p.land_use_code = '001'           then 'Single Family'
        when p.land_use_code = '004'           then 'Condo'
        when p.land_use_code in ('003', '008') then 'Multi-Family'
        else 'Other'
    end as property_type
from sales s
left join parcels p
  on p.county_no = s.county_no
 and p.parcel_id = s.parcel_id