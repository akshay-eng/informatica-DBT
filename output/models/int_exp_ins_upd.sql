-- Layer: intermediate
-- Transformation: exp_INS_UPD (type: Expression)
-- TODO: replace the placeholder logic below with the actual expression/lookup logic.
WITH upstream_1 AS (
    SELECT * FROM {{ ref('int_agg_remove_dups') }}
),
upstream_2 AS (
    SELECT * FROM {{ ref('int_lkp_client') }}
)

-- LLM SUGGESTION START
WITH agg_remove_dups AS (
    SELECT *
    FROM {{ ref('int_agg_remove_dups') }}
),
client_lookup AS (
    SELECT *
    FROM {{ ref('int_lkp_client') }}
)
SELECT 
    io_FIRST_NAME,
    io_LAST_NAME,
    io_EMAIL_ID,
    io_CHANNEL_ID,
    io_UPD_CLIENT_ID,
    io_EX_CHANNEL_ID,
    io_EX_EMAIL_ID,
    io_EX_FNAME,
    io_EX_LNAME,
    io_EX_PHONE,
    io_EX_ADDRESS,
    io_EX_LANG_PREF,
    io_EX_SRC_REF_ID,
    CURRENT_TIMESTAMP AS o_UPDATE_DATE,
    {{ var('username') }} AS o_USER_ID,
    {{ var('schema_name') }} AS o_CASL_SCHEMA
FROM 
    agg_remove_dups
LEFT JOIN 
    client_lookup ON 
        agg_remove_dups.io_FIRST_NAME = client_lookup.io_FIRST_NAME AND
        agg_remove_dups.io_LAST_NAME = client_lookup.io_LAST_NAME AND
        agg_remove_dups.io_CHANNEL_ID = client_lookup.io_EX_CHANNEL_ID AND
        agg_remove_dups.io_EMAIL_ID = client_lookup.io_EX_EMAIL_ID
-- LLM SUGGESTION END
-- LLM NOTES: This SQL replicates the PowerCenter transformation by creating CTEs for upstream models and selecting fields while performing a LEFT JOIN for lookups. The output fields include the necessary expressions and variables.
