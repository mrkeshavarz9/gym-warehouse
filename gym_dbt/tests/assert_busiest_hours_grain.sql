SELECT
    branch_name,
    day_name,
    hour,
    COUNT(*) AS times_found
FROM {{ ref('busiest_hours')}}
GROUP BY branch_name, day_name, hour
HAVING COUNT(*) > 1