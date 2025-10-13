-- Layer: intermediate
-- Transformation: exp_CHANNEL_ID (type: Expression)
-- TODO: replace the placeholder logic below with the actual expression/lookup logic.
WITH upstream_1 AS (
    SELECT * FROM {{ ref('stg_stg_broker_gen') }}
)

-- LLM SUGGESTION START
WITH broker_data AS (
    SELECT 
        VALID_IND AS io_VALID_IND,
        CHANNEL_NAME AS i_CHANNEL_NAME,
        EMAIL AS io_EMAIL,
        FIRST_NAME AS io_FIRST_NAME,
        LAST_NAME AS io_LAST_NAME,
        UNSUB_DATE AS io_UNSUBSCRIBE_DATE,
        NAME AS i_NAME,
        BROKERAGE_NAME AS i_BROKERAGE_NAME
    FROM {{ ref('stg_stg_broker_gen') }}
),

v_name AS (
    SELECT 
        CASE 
            WHEN io_VALID_IND IS NULL THEN i_BROKERAGE_NAME 
            ELSE i_BROKERAGE_NAME || '-' || i_NAME 
        END AS v_NAME,
        i_CHANNEL_NAME
    FROM broker_data
)

SELECT 
    io_EMAIL,
    io_FIRST_NAME,
    io_LAST_NAME,
    io_UNSUBSCRIBE_DATE,
    i_NAME,
    (SELECT {{ ref('int_lkp_communication_channel') }}.CHANNEL_ID 
     FROM {{ ref('int_lkp_communication_channel') }} 
     WHERE v_NAME = v_name.v_NAME AND i_CHANNEL_NAME = v_name.i_CHANNEL_NAME) AS v_CHANNEL_ID,
    io_VALID_IND,
    io_EMAIL || '|' || io_FIRST_NAME || '|' || io_LAST_NAME || '|' || io_UNSUBSCRIBE_DATE || '|' || i_NAME AS o_RECORD_DETAILS
FROM broker_data
JOIN v_name ON broker_data.i_CHANNEL_NAME = v_name.i_CHANNEL_NAME;
-- LLM SUGGESTION END
-- LLM NOTES: This SQL replicates the PowerCenter transformation logic for the int_exp_channel_id model. It includes a CTE for upstream data from stg_stg_broker_gen and processes the expressions and lookups accordingly.
