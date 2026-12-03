import random
from datetime import date, timedelta, time
from db import get_connection, get_ids

random.seed(42)

hours = [5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21]
hour_weights = [2, 8, 8, 5, 3, 2, 2, 3, 2, 2, 2, 4, 8, 8, 5, 3, 1]

def pick_checkin_time():
    hour=random.choices(hours, weights=hour_weights)[0]
    minute=random.randint(0, 59)
    return time(hour, minute)


if __name__  == "__main__":
    conn = get_connection()
    cur = conn.cursor()

    branch_ids = get_ids(cur, "branch_id", "dim_branch")

    cur.execute("""
        SELECT
            member_id
        FROM dim_member
        WHERE card_number NOT IN ('GYM-1019', 'GYM-1020')
    """)
    rows = cur.fetchall()
    active_member_ids = []
    for row in rows:
        active_member_ids.append(row[0])

    checkin_rows = []
    start = date(2025, 1, 1)
    end = date(2025, 12, 31)
    d = start
    while d <= end:
        date_key = int(d.strftime("%Y%m%d"))
        if d.weekday() >= 5:
            count_day = random.randint(6, 10)
        else:
            count_day = random.randint(12, 16)

        today_members = random.sample(active_member_ids, count_day)
        for member in today_members:
            rand_branch = random.choice(branch_ids)
            rand_time = pick_checkin_time()
            new_row = (member, rand_branch, date_key, rand_time)
            checkin_rows.append(new_row)
        d = d + timedelta(days=1)
    print(len(checkin_rows))

    cur.execute("TRUNCATE TABLE fact_checkins RESTART IDENTITY")
    cur.executemany("""
        INSERT INTO fact_checkins (member_id, branch_id, date_key, checkin_time)
        VALUES(%s, %s, %s, %s)
    """, checkin_rows)

    conn.commit()
    cur.close()
    conn.close()