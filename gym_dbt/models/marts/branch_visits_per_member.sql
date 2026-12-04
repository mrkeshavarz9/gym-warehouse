SELECT
    b.branch_name,
    COUNT(*) AS checkins,
    COUNT(DISTINCT member_id) AS members,
    ROUND(COUNT(*)::numeric / COUNT(DISTINCT member_id), 2) AS checkins_per_member
FROM {{ ref('stg_branches')}} AS b 
JOIN {{ ref('stg_checkins')}} AS ch ON b.branch_id = ch.branch_id
GROUP BY b.branch_name
ORDER BY checkins_per_member DESC