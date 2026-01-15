import sqlite3
import streamlit as st
from app.config import DB_PATH

@st.cache_resource
def get_conn():
    return sqlite3.connect(DB_PATH, check_same_thread=False)

def init_db():
    conn = get_conn()
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY,
        username TEXT UNIQUE,
        password_hash TEXT,
        role TEXT
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS children(
        id INTEGER PRIMARY KEY,
        parent_id INTEGER,
        name TEXT,
        age INTEGER,
        gender TEXT
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS screenings(
        id INTEGER PRIMARY KEY,
        child_id INTEGER,
        answers TEXT,
        total_score INTEGER,
        risk_level TEXT,
        created_at TEXT
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS password_reset (
        username TEXT PRIMARY KEY,
        otp TEXT,
        created_at TEXT
    )
    """)

    conn.commit()
