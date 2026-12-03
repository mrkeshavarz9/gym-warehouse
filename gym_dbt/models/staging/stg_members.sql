SELECT  
    member_id,
    member_name,
    membership_type,
    card_number,
    join_date
FROM {{source('gym_db', 'dim_member')}}