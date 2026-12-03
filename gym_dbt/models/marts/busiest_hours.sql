SELECT  
    branch_name,
    day_name,
    EXTRACT(HOUR FROM checkin_time) AS hour,
    COUNT(*) AS checkins
FROM {{ ref('stg_branches')}} AS b 
JOIN {{ ref('stg_checkins')}} AS ch ON b.branch_id = ch.branch_id
JOIN {{ ref('stg_dates')}} AS d ON ch.date_key = d.date_key
GROUP BY branch_name, day_name, hour
ORDER BY checkins DESC
