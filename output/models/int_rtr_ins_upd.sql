-- Layer: intermediate
-- Transformation: rtr_INS_UPD (type: Router)
-- TODO: replace the placeholder logic below with the actual expression/lookup logic.
WITH upstream_1 AS (
    SELECT * FROM {{ ref('int_exp_ins_upd') }}
)

-- LLM SUGGESTION START
WITH exp_ins_upd_data AS (
    SELECT *
    FROM {{ ref('int_exp_ins_upd') }}
)
SELECT 
    io_FIRST_NAME AS io_FIRST_NAME1,
    io_LAST_NAME AS io_LAST_NAME1,
    io_EMAIL_ID AS io_EMAIL_ID1,
    io_CHANNEL_ID AS io_CHANNEL_ID1,
    o_UPD_CLIENT_ID AS o_UPD_CLIENT_ID1,
    o_EX_CHANNEL_ID AS o_EX_CHANNEL_ID1,
    o_EX_EMAIL_ID AS o_EX_EMAIL_ID1,
    o_EX_FNAME AS o_EX_FNAME1,
    o_EX_LNAME AS o_EX_LNAME1,
    o_EX_PHONE AS o_EX_PHONE1,
    o_EX_ADDRESS AS o_EX_ADDRESS1,
    o_EX_LANG_PREF AS o_EX_LANG_PREF1,
    io_EX_SRC_REF_ID AS io_EX_SRC_REF_ID1,
    o_UPDATE_DATE AS o_UPDATE_DATE1,
    o_CASL_SCHEMA AS o_CASL_SCHEMA1,
    o_USER_ID AS o_USER_ID1
FROM exp_ins_upd_data
-- TODO: Implement logic for routing based on conditions
-- LLM SUGGESTION END
-- LLM NOTES: This dbt model replicates the PowerCenter Router transformation by selecting fields from the upstream model 'int_exp_ins_upd'. The output fields are aliased to match the expected output names. A TODO comment is included to indicate where routing logic should be implemented.
