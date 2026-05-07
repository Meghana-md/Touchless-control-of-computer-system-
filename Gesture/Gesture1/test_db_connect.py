import db_connect
import traceback

def main():
    try:
        print("➡️ Attempting DB connection...")
        conn = db_connect.get_connection()
        print("🔗 Connection object:", conn)
        cur = conn.cursor()
        cur.execute("SELECT VERSION()")
        ver = cur.fetchone()
        print("✅ Connected — MySQL version:", ver)
        cur.close()
        conn.close()
    except Exception:
        print("❌ Connection failed:")
        traceback.print_exc()

if __name__ == "__main__":
    main()