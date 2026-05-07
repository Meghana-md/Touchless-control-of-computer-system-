import importlib, traceback, db_connect, mysql.connector

def show_module_info():
    print("db_connect module file:", getattr(db_connect, "__file__", None))
    print("mysql.connector module file:", getattr(mysql.connector, "__file__", None))

def test_connect():
    try:
        print("➡️ Calling db_connect.get_connection() ...")
        conn = db_connect.get_connection()
        print("🔗 Connection object:", conn)
        cur = conn.cursor()
        cur.execute("SELECT VERSION()")
        print("✅ MySQL version:", cur.fetchone())
        cur.close()
        conn.close()
    except Exception:
        print("❌ Connection failed:")
        traceback.print_exc()

if __name__ == "__main__":
    show_module_info()
    test_connect()