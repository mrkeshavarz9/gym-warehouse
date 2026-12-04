SELECT
    membership_type,
    COUNT(DISTINCT m.member_id) AS members,
    ROUND(COUNT(ch.checkin_id)::numeric / COUNT(DISTINCT m.member_id), 2) AS checkins_per_member,
    COUNT(ch.checkin_id) AS checkins
FROM {{ ref('stg_members')}} AS m
LEFT JOIN {{ ref('stg_checkins')}} AS ch ON m.member_id = ch.member_id
GROUP BY membership_type
ORDER BY checkins_per_member DESC

