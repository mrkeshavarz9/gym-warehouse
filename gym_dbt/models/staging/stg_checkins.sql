SELECT
    checkin_id,
    member_id,
    branch_id,
    date_key,
    checkin_time
FROM {{source('gym_db', 'fact_checkins')}}