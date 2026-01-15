import hashlib 
from app.db import get_conn

def hash_pw(pw):
    return hashlib.sha256(pw.encode()).hexdigest()

def authenticate(username, password):
    conn = get_conn()
    c = conn.cursor()
    c.execute(
        "SELECT id, username, role FROM users WHERE username=? AND password_hash=?",
        (username, hash_pw(password))
    )
    row = c.fetchone()
    return {"id": row[0], "username": row[1], "role": row[2]} if row else None

def register_user(username, password):
    try:
        conn = get_conn()
        c = conn.cursor()
        c.execute(
            "INSERT INTO users VALUES (NULL,?,?,?)",
            (username, hash_pw(password), "parent")
        )
        conn.commit()
        return True
    except:
        return False
