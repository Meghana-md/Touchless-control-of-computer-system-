import socket
import traceback

def _tcp_probe(host, port, timeout=3.0):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect((host, port))
        return True
    finally:
        s.close()

def get_connection():
    host = "127.0.0.1"
    port = 3306

    print("[db_connect] probing", host, port, flush=True)
    _tcp_probe(host, port)
    print("[db_connect] probe ok", flush=True)

    # Try mysql.connector with the options that worked earlier
    try:
        import mysql.connector
        print("[db_connect] trying mysql.connector (use_pure=True)...", flush=True)
        conn = mysql.connector.connect(
            host=host,
            port=port,
            user="gesture_user",
            password="gesture_pass_ChangeMe",
            database="gesture_app",
            connection_timeout=5,
            use_pure=True,
            auth_plugin='mysql_native_password'
        )
        print("[db_connect] mysql.connector ok", flush=True)
        return conn
    except Exception:
        print("[db_connect] mysql.connector failed, will try PyMySQL", flush=True)
        traceback.print_exc()

    # Fallback to PyMySQL
    try:
        import pymysql
        print("[db_connect] trying PyMySQL...", flush=True)
        conn = pymysql.connect(
            host=host,
            port=port,
            user="gesture_user",
            password="gesture_pass_ChangeMe",
            database="gesture_app",
            connect_timeout=5
        )
        print("[db_connect] PyMySQL ok", flush=True)
        return conn
    except Exception:
        print("[db_connect] PyMySQL failed", flush=True)
        traceback.print_exc()
        raise