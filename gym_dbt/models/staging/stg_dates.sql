SELECT
    date_key,
    full_date,
    day_name,
    year,
    quarter,
    month,
    is_weekend,
    is_holiday
FROM {{source('gym_db', 'dim_date')}}