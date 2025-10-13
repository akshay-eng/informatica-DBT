-- Layer: marts
-- Target: CLIENT
-- TODO: ensure columns and business rules match the PowerCenter target.
SELECT
    *
FROM {{ ref('int_rtr_ins_upd') }}
-- TODO: add additional joins/aggregations as needed.
-- LLM SUGGESTION START
WITH rtr_ins_upd_data AS (
    SELECT
        o_EX_CHANNEL_ID3 AS CHANNEL_ID,
        o_EX_FNAME3 AS FIRST_NAME,
        o_EX_LNAME3 AS LAST_NAME,
        o_UPDATE_DATE3 AS LAST_UPDATED_TIMESTAMP,
        o_EX_PHONE3 AS PHONE_NUMBER,
        o_EX_ADDRESS3 AS ADDRESS,
        o_EX_LANG_PREF3 AS LANGUAGE_PREFERENCE,
        o_USER_ID3 AS LAST_UPDATED_BY,
        o_UPD_CLIENT_ID3 AS CLIENT_ID,
        o_EX_EMAIL_ID3 AS EMAIL_ADDRESS,
        o_UPDATE_DATE1 AS CREATE_TIMESTAMP,
        io_EMAIL_ID1 AS EMAIL_ADDRESS,
        o_USER_ID1 AS LAST_UPDATED_BY,
        io_CHANNEL_ID1 AS CHANNEL_ID,
        io_FIRST_NAME1 AS FIRST_NAME,
        io_LAST_NAME1 AS LAST_NAME,
        o_USER_ID1 AS CREATED_BY,
        o_CASL_SCHEMA1 AS i_CASL_SCHEMA,
        o_UPD_CLIENT_ID3 AS o_UPD_CLIENT_ID,
        io_FIRST_NAME3 AS io_FIRST_NAME,
        io_LAST_NAME3 AS io_LAST_NAME,
        o_UPDATE_DATE3 AS o_UPDATE_DATE3,
        o_USER_ID3 AS o_USER_ID3
    FROM {{ ref('int_rtr_ins_upd') }}
),
upd_client_data AS (
    SELECT
        io_FIRST_NAME AS FIRST_NAME,
        io_LAST_NAME AS LAST_NAME,
        o_USER_ID3 AS LAST_UPDATED_BY,
        o_UPDATE_DATE3 AS LAST_UPDATED_TIMESTAMP,
        o_UPD_CLIENT_ID AS CLIENT_ID
    FROM {{ ref('int_upd_client') }}
),
sql_client_id_data AS (
    SELECT
        o_CLIENT_ID AS CLIENT_ID
    FROM {{ ref('int_sql_client_id') }}
),
agg_remove_dups_data AS (
    SELECT
        io_EMAIL AS i_EMAIL_ID,
        io_CHANNEL_ID AS i_CHANNEL_ID
    FROM {{ ref('int_agg_remove_dups') }}
)
SELECT
    *
FROM rtr_ins_upd_data
-- TODO: add additional joins/aggregations as needed.
-- LLM SUGGESTION END
-- LLM NOTES: This SQL replicates the PowerCenter transformation logic by creating CTEs for each upstream model. The final SELECT statement pulls from the 'rtr_ins_upd_data' CTE, which is based on the 'int_rtr_ins_upd' model. Additional joins or aggregations can be added as needed.
