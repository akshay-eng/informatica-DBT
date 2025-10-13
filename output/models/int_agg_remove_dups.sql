-- Layer: intermediate
-- Transformation: agg_REMOVE_DUPS (type: Aggregator)
-- TODO: replace the placeholder logic below with the actual expression/lookup logic.
WITH upstream_1 AS (
    SELECT * FROM {{ ref('int_srt_email_id') }}
)

-- LLM SUGGESTION START
WITH email_data AS (
    SELECT *
    FROM {{ ref('int_srt_email_id') }}
)
SELECT 
    io_CHANNEL_ID,
    io_EMAIL,
    MAX(io_FIRST_NAME) AS io_FIRST_NAME,
    MAX(io_LAST_NAME) AS io_LAST_NAME
FROM email_data
GROUP BY 
    io_CHANNEL_ID,
    io_EMAIL;
-- LLM SUGGESTION END
-- LLM NOTES: This SQL replicates the aggregation logic from the PowerCenter transformation by grouping on io_CHANNEL_ID and io_EMAIL, while selecting the maximum values for io_FIRST_NAME and io_LAST_NAME.
