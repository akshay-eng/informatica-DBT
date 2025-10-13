-- Layer: staging
-- Source: STG_BROKER_GEN
-- TODO: confirm column list and apply basic cleaning if required.
select
    *
from {{ source('raw_powercenter', 'stg_broker_gen') }}
-- TODO: add filters/transformations if needed.
