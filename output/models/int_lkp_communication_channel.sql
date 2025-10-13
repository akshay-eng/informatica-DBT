-- Layer: intermediate
-- Transformation: lkp_COMMUNICATION_CHANNEL (type: Lookup Procedure)
-- TODO: replace the placeholder logic below with the actual expression/lookup logic.
WITH upstream_1 AS (
    SELECT * FROM {{ ref('TODO_UPSTREAM_MODEL') }}
)
SELECT
    *
FROM upstream_1
-- TODO: add JOINs/expressions/lookups to match PowerCenter transformation.
-- LLM SUGGESTION START
WITH communication_channel_data AS (
    SELECT 
        CC.CHANNEL_ID AS CHANNEL_ID,
        COALESCE(CC.NAME, 'NO_NAME') AS NAME,
        CC.CHANNEL_NAME AS CHANNEL_NAME
    FROM 
        {{ source('schema_name', 'COMMUNICATION_CHANNEL') }} CC
    WHERE 
        CC.PARENT_CHANNEL = 'BROKER'
)
SELECT 
    *
FROM 
    communication_channel_data
WHERE 
    NAME = {{ var('i_NAME') }} AND 
    CHANNEL_NAME = {{ var('i_CHANNEL_NAME') }}
-- LLM SUGGESTION END
-- LLM NOTES: This dbt SQL replicates the PowerCenter lookup transformation for the communication channel. It selects data from the COMMUNICATION_CHANNEL source table, applying the specified conditions for NAME and CHANNEL_NAME. The output includes CHANNEL_ID, NAME, and CHANNEL_NAME, with a default value for NAME if it is NULL.
