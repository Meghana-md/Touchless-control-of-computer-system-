import mysql.connector, traceback
try:
    print("➡️ mysql.connector connect (use_pure=True, auth_native)...")
    conn = mysql.connector.connect(
        host="127.0.0.1", port=3306,
        user="gesture_user", password="gesture_pass_ChangeMe",
        database="gesture_app", connection_timeout=5,
        use_pure=True, auth_plugin='mysql_native_password'
    )
    print("✅ connected:", conn)
    conn.close()
except Exception:
    print("❌ failed:")
    traceback.print_exc()