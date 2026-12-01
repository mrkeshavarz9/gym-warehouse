from db import get_connection
import sys
from datetime import date, timedelta


branches = [
    ("Bondi Beach", "Bondi"),
    ("Manly Wharf", "Manly"),
    ("Parramatta Central", "Parramatta"),
    ("Chatswood Plaza", "Chatswood"),
]

members = [
    ("Lara Smith", "monthly", "GYM-1001", date(2024, 1, 15)),
    ("Tina Nguyen", "yearly", "GYM-1002", date(2024, 2, 3)),
    ("James Brown", "monthly", "GYM-1003", date(2024, 2, 20)),
    ("David Lee", "yearly", "GYM-1004", date(2024, 3, 8)),
    ("Emma Wilson", "monthly", "GYM-1005", date(2024, 3, 25)),
    ("Oliver Chen", "yearly", "GYM-1006", date(2024, 4, 11)),
    ("Mia Patel", "monthly", "GYM-1007", date(2024, 5, 2)),
    ("Noah Taylor", "yearly", "GYM-1008", date(2024, 5, 19)),
    ("Ava Kim", "monthly", "GYM-1009", date(2024, 6, 7)),
    ("Liam Martin", "yearly", "GYM-1010", date(2024, 6, 30)),
    ("Sophie Wang", "monthly", "GYM-1011", date(2024, 7, 14)),
    ("Jack Thompson", "yearly", "GYM-1012", date(2024, 8, 1)),
    ("Chloe Anderson", "monthly", "GYM-1013", date(2024, 8, 22)),
    ("William Singh", "yearly", "GYM-1014", date(2024, 9, 9)),
    ("Grace Liu", "monthly", "GYM-1015", date(2024, 9, 28)),
    ("Henry White", "yearly", "GYM-1016", date(2024, 10, 16)),
    ("Ella Harris", "monthly", "GYM-1017", date(2024, 11, 4)),
    ("Lucas Walker", "yearly", "GYM-1018", date(2024, 11, 23)),
    ("Zoe Clark", "monthly", "GYM-1019", date(2024, 12, 10)),
    ("Ethan Hall", "yearly", "GYM-1020", date(2024, 12, 29)),
]

holidays = {
    date(2025, 1, 1),    # New Year's Day
    date(2025, 1, 27),   # Australia Day (observed)
    date(2025, 4, 18),   # Good Friday
    date(2025, 4, 19),   # Easter Saturday
    date(2025, 4, 20),   # Easter Sunday
    date(2025, 4, 21),   # Easter Monday
    date(2025, 4, 25),   # Anzac Day
    date(2025, 6, 9),    # King's Birthday
    date(2025, 10, 6),   # Labour Day
    date(2025, 12, 25),  # Christmas Day
    date(2025, 12, 26),  # Boxing Day
}

def build_date_row(d):
    date_key = int(d.strftime("%Y%m%d"))
    full_date = d
    day_name = d.strftime("%A")
    year = d.year
    quarter = (d.month - 1) // 3 + 1
    month = d.month
    is_weekend = d.weekday() >= 5
    is_holiday = d in holidays
    row = (date_key, full_date, day_name, year, quarter, month, is_weekend, is_holiday)
    return row


date_rows = []
start = date(2025, 1, 1)
end = date(2025, 12, 31)
d = start
while d <= end:
    row = build_date_row(d)
    date_rows.append(row)
    d = d + timedelta(days=1)


def load_branches(cur):
    cur.executemany("""
        INSERT INTO dim_branch (branch_name, suburb)
        VALUES (%s, %s)
        ON CONFLICT (branch_name) DO NOTHING
    """, branches)

def load_members(cur):
    cur.executemany("""
        INSERT INTO dim_member (member_name, membership_type, card_number, join_date)
        VALUES (%s, %s, %s, %s)
        ON CONFLICT (card_number) DO NOTHING
""", members)
    
def load_dates(cur):
    cur.executemany("""
        INSERT INTO dim_date (date_key, full_date, day_name, year, quarter, month, is_weekend, is_holiday)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (date_key) DO NOTHING
""", date_rows)


def load_dimension(choice, cur):
    if choice == "branches":
        load_branches(cur)
    elif choice == "members":
        load_members(cur)
    elif choice == "dates":
        load_dates(cur)
    else:
        raise ValueError (f"Unknown dimension: {choice}")



if __name__  == "__main__":
    conn = get_connection()
    cur = conn.cursor()
    choice = sys.argv[1]
    load_dimension(choice, cur)

    conn.commit()
    cur.close()
    conn.close()
    print(f"{choice} loaded!")