SELECT
    branch_id,
    branch_name,
    suburb
FROM {{source('gym_db', 'dim_branch')}}