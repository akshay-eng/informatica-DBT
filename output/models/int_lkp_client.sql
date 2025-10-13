-- Layer: intermediate
-- Transformation: lkp_CLIENT (type: Lookup Procedure)
-- TODO: replace the placeholder logic below with the actual expression/lookup logic.
WITH upstream_1 AS (
    SELECT * FROM {{ ref('int_agg_remove_dups') }}
)

-- LLM SUGGESTION START
WITH agg_remove_dups AS (
    SELECT * FROM {{ ref('int_agg_remove_dups') }}
)
SELECT 
    CLIENT.CLIENT_ID AS CLIENT_ID,
    CLIENT.EMAIL_ADDRESS AS EMAIL_ADDRESS,
    CLIENT.CHANNEL_ID AS CHANNEL_ID,
    CLIENT.FIRST_NAME AS FIRST_NAME,
    CLIENT.LAST_NAME AS LAST_NAME,
    CLIENT.PHONE_NUMBER AS PHONE_NUMBER,
    CLIENT.ADDRESS AS ADDRESS,
    CLIENT.LANGUAGE_PREFERENCE AS LANGUAGE_PREFERENCE
FROM {{ source('$$P_CASL_Schema', 'CLIENT') }} AS CLIENT
LEFT JOIN agg_remove_dups
    ON CLIENT.EMAIL_ADDRESS = agg_remove_dups.i_EMAIL_ID
    AND CLIENT.CHANNEL_ID = agg_remove_dups.i_CHANNEL_ID;
-- LLM SUGGESTION END
-- LLM NOTES: This SQL replicates the lookup logic from PowerCenter, joining the CLIENT table with the aggregated data from int_agg_remove_dups based on EMAIL_ADDRESS and CHANNEL_ID.
