with src as (
    select * from {{ source('raw', 'nal') }}
)

select
    lpad(trim(co_no), 2, '0')                                       as county_no,
    trim(parcel_id)                                                 as parcel_id,
    nullif(trim(asmnt_yr), '')::int                                 as assessment_year,
    lpad(trim(dor_uc), 3, '0')                                      as land_use_code,
    nullif(trim(jv), '')::numeric                                   as just_value,
    nullif(trim(tot_lvg_area), '')::numeric                         as living_sqft,
    nullif(trim(act_yr_blt), '')::int                               as year_built,
    nullif(trim(no_res_unts), '')::int                              as residential_units,
    initcap(trim(phy_addr1))                                        as address,
    initcap(trim(phy_city))                                         as city,
    left(regexp_replace(phy_zipcd, '[^0-9]', '', 'g'), 5)           as zip,
    coalesce(nullif(trim(exmpt_01), '')::numeric, 0) > 0            as is_homestead
from src
where parcel_id is not null