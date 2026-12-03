
import os
from dotenv import load_dotenv
import psycopg2


def get_connection():
    load_dotenv()
    password = os.environ.get("POSTGRES_PASSWORD")
    if password is None:
        raise ValueError("POSTGRES_PASSWORD in .env file is missing!!!")

    host = os.environ.get("DB_HOST","127.0.0.1")
    port = os.environ.get("DB_PORT","5434")

    conn = psycopg2.connect(
    host=host,
    port=port,
    dbname="gym_db",
    user="gym_admin",
    password=password
    )
    return conn

def get_ids(cur, id_column, table):
    cur.execute(f"SELECT {id_column} FROM {table}")
    rows = cur.fetchall()
    ids = []
    for row in rows:
        ids.append(row[0])
    return ids