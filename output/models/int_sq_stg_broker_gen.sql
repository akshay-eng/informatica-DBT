-- Layer: intermediate
-- Transformation: sq_STG_BROKER_GEN (type: Source Qualifier)
-- TODO: replace the placeholder logic below with the actual expression/lookup logic.
WITH upstream_1 AS (
    SELECT * FROM {{ ref('stg_stg_broker_gen') }}
)

-- LLM SUGGESTION START
WITH stg_broker_gen AS (
    SELECT *
    FROM {{ ref('stg_stg_broker_gen') }}
)
SELECT 
    EMAIL,
    FIRST_NAME,
    LAST_NAME,
    SOURCE,
    PARENT_CHANNEL,
    CHANNEL_NAME,
    BROKERAGE_NAME,
    NAME,
    UNSUB_DATE,
    VALID_IND,
    FILE_NAME
FROM stg_broker_gen
-- LLM SUGGESTION END
-- LLM NOTES: This SQL replicates the Source Qualifier transformation from PowerCenter by selecting all fields from the staging model 'stg_stg_broker_gen' and renaming the CTE to 'stg_broker_gen' for clarity.
