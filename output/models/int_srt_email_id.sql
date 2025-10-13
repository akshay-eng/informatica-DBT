-- Layer: intermediate
-- Transformation: srt_EMAIL_ID (type: Sorter)
-- TODO: replace the placeholder logic below with the actual expression/lookup logic.
WITH upstream_1 AS (
    SELECT * FROM {{ ref('int_rtr_val_inval_grps') }}
)

-- LLM SUGGESTION START
WITH rtr_val_inval_grps AS (
    SELECT * FROM {{ ref('int_rtr_val_inval_grps') }}
)
SELECT 
    io_EMAIL,
    io_CHANNEL_ID,
    io_FIRST_NAME,
    io_LAST_NAME
FROM rtr_val_inval_grps
ORDER BY io_EMAIL ASC, io_CHANNEL_ID ASC
-- LLM SUGGESTION END
-- LLM NOTES: This SQL replicates the sorting logic from the PowerCenter sorter transformation for the model int_srt_email_id, sorting records by io_EMAIL and io_CHANNEL_ID in ascending order.
