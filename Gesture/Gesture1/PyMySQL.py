import pymysql, traceback
try:
    print("➡️ PyMySQL connect...")
    conn = pymysql.connect(host="127.0.0.1", port=3306,
                           user="gesture_user", password="gesture_pass_ChangeMe",
                           database="gesture_app", connect_timeout=5)
    print("✅ PyMySQL connected:", conn)
    conn.close()
except Exception:
    print("❌ PyMySQL failed:")
    traceback.print_exc()