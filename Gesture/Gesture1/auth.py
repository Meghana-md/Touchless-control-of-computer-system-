import traceback
import bcrypt
from db_connect import get_connection

def ensure_users_table(conn):
    cur = conn.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
      id INT AUTO_INCREMENT PRIMARY KEY,
      email VARCHAR(255) UNIQUE NOT NULL,
      username VARCHAR(100),
      password_hash VARCHAR(255) NOT NULL,
      created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    ) ENGINE=InnoDB;
    """)
    conn.commit()
    cur.close()

def register_user(email, username, password):
    """Return True on success, False on failure."""
    conn = None
    cur = None
    try:
        conn = get_connection()
        ensure_users_table(conn)
        cur = conn.cursor()
        pw_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        cur.execute("INSERT INTO users (email, username, password_hash) VALUES (%s, %s, %s)",
                    (email, username, pw_hash))
        conn.commit()
        return True
    except Exception:
        traceback.print_exc()
        return False
    finally:
        if cur: cur.close()
        if conn: conn.close()

def verify_user(email, password):
    """Return True if credentials valid, else False."""
    conn = None
    cur = None
    try:
        conn = get_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT password_hash FROM users WHERE email = %s", (email,))
        row = cur.fetchone()
        if not row:
            return False
        stored = row["password_hash"].encode("utf-8")
        return bcrypt.checkpw(password.encode("utf-8"), stored)
    except Exception:
        traceback.print_exc()
        return False
    finally:
        if cur: cur.close()
        if conn: conn.close()