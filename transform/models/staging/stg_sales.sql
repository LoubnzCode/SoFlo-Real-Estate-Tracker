with src as (
    select * from {{ source('raw', 'sdf') }}
)

select
    lpad(trim(co_no), 2, '0')                               as county_no,
    trim(parcel_id)                                         as parcel_id,
    nullif(trim(sale_prc), '')::numeric                     as sale_price,
    trim(sale_yr)::int                                      as sale_year,
    trim(sale_mo)::int                                      as sale_month,
    make_date(trim(sale_yr)::int, trim(sale_mo)::int, 1)    as sale_month_start,
    lpad(trim(qual_cd), 2, '0')                             as qualification_code,
    coalesce(lpad(trim(qual_cd), 2, '0') in (
        {% for c in var('qualified_sale_codes') %}'{{ c }}'{% if not loop.last %},{% endif %}{% endfor %}
    ), false)                                               as is_qualified,
    nullif(trim(multi_par_sal), '') is not null             as is_multi_parcel,
    _source_file
from src
where parcel_id is not null
  and trim(sale_yr) ~ '^[0-9]{4}$'
  and trim(sale_mo) ~ '^(0?[1-9]|1[0-2])$'