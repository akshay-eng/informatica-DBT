-- Layer: marts
-- Target: CLIENT_AUDIT_DETAILS
-- TODO: ensure columns and business rules match the PowerCenter target.
SELECT
    *
FROM {{ ref('int_rtr_ins_upd') }}
-- TODO: add additional joins/aggregations as needed.
-- LLM SUGGESTION START
-- Target: CLIENT_AUDIT_DETAILS
-- TODO: ensure columns and business rules match the PowerCenter target.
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
        o_EX_EMAIL_ID3 AS EMAIL_ADDRESS
    FROM {{ ref('int_rtr_ins_upd') }}
)
SELECT *
FROM rtr_ins_upd_data
-- TODO: add additional joins/aggregations as needed.
-- LLM SUGGESTION END
-- LLM NOTES: This SQL replicates the PowerCenter transformation by selecting fields from the int_rtr_ins_upd model and renaming them to match the target CLIENT_AUDIT_DETAILS. Additional joins or aggregations can be added as needed.
