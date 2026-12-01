from db import get_connection
import sys
from datetime import date, timedelta


branches = [
    ("Bondi Beach", "Bondi"),
    ("Manly Wharf", "Manly"),
    ("Parramatta Central", "Parramatta"),
    ("Chatswood Plaza", "Chatswood"),
]





def load_branches(cur):
    cur.executemany("""
        INSERT INTO dim_branch (branch_name, suburb)
        VALUES (%s, %s)
        ON CONFLICT (branch_name) DO NOTHING

    """, branches)


def load_dimension(choice, cur):
    if choice == "branches":
        load_branches(cur)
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