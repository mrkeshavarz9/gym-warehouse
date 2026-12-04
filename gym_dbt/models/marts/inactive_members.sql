SELECT
    member_name,
    card_number,
    membership_type
FROM {{ ref('stg_members')}} AS m
LEFT JOIN {{ ref('stg_checkins')}} AS ch ON m.member_id = ch.member_id
    AND ch.date_key BETWEEN 20251201 AND 20251231
WHERE ch.checkin_id IS NULL 
    

