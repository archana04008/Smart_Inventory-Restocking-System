import os
from pathlib import Path
import pymysql
import pandas as pd
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent / ".env")

def get_connection():
    return pymysql.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", 3306)), # Default MySQL port
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "smart_inventory"),
        cursorclass=pymysql.cursors.DictCursor
    )

def fetch_df(sql, params=None):
    with get_connection() as conn:
        return pd.read_sql(sql, conn, params=params)

def fetch_one(sql, params=None):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchone()

def execute(sql, params=None):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            n = cur.rowcount
            conn.commit()
            return n