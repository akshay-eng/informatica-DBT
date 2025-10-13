-- Layer: marts
-- Target: COMMUNICATION_CHANNEL
-- TODO: ensure columns and business rules match the PowerCenter target.
SELECT
    *
FROM {{ ref('TODO_INTERMEDIATE_MODEL') }}
-- TODO: add additional joins/aggregations as needed.
