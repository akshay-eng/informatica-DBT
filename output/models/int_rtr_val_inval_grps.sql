-- Layer: intermediate
-- Transformation: rtr_VAL_INVAL_GRPS (type: Router)
-- TODO: replace the placeholder logic below with the actual expression/lookup logic.
WITH upstream_1 AS (
    SELECT * FROM {{ ref('int_exp_channel_id') }}
)

-- LLM SUGGESTION START
WITH exp_channel_id_data AS (
    SELECT * FROM {{ ref('int_exp_channel_id') }}
),
valid_group AS (
    SELECT 
        io_FIRST_NAME AS io_FIRST_NAME1,
        io_LAST_NAME AS io_LAST_NAME1,
        io_EMAIL AS io_EMAIL1,
        io_CHANNEL_ID AS io_CHANNEL_ID1,
        io_VALID_EMAIL_IND AS io_VALID_EMAIL_IND1,
        io_RECORD_DETAILS AS io_RECORD_DETAILS1
    FROM exp_channel_id_data
    WHERE io_VALID_EMAIL_IND = 'Y'
),
invalid_group AS (
    SELECT 
        io_FIRST_NAME AS io_FIRST_NAME3,
        io_LAST_NAME AS io_LAST_NAME3,
        io_EMAIL AS io_EMAIL3,
        io_CHANNEL_ID AS io_CHANNEL_ID3,
        io_VALID_EMAIL_IND AS io_VALID_EMAIL_IND3,
        io_RECORD_DETAILS AS io_RECORD_DETAILS3
    FROM exp_channel_id_data
    WHERE io_VALID_EMAIL_IND = 'N'
),
default_group AS (
    SELECT 
        io_FIRST_NAME AS io_FIRST_NAME2,
        io_LAST_NAME AS io_LAST_NAME2,
        io_EMAIL AS io_EMAIL2,
        io_CHANNEL_ID AS io_CHANNEL_ID2,
        io_VALID_EMAIL_IND AS io_VALID_EMAIL_IND2,
        io_RECORD_DETAILS AS io_RECORD_DETAILS2
    FROM exp_channel_id_data
    WHERE io_VALID_EMAIL_IND IS NULL
)
SELECT * FROM valid_group
UNION ALL
SELECT * FROM invalid_group
UNION ALL
SELECT * FROM default_group;
-- LLM SUGGESTION END
-- LLM NOTES: This dbt model replicates the Router transformation from PowerCenter by creating three groups: valid, invalid, and default. Each group filters records based on the 'io_VALID_EMAIL_IND' field and selects the appropriate fields for output.
