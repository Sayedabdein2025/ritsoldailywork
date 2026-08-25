import mysql.connector, time, socket
print("Testing MySQL connection...")
socket.setdefaulttimeout(5)
t0 = time.time()
try:
    conn = mysql.connector.connect(
        host="localhost", user="root",
        password="Lattaptan@111",
        database="dailyworkdb", port=33061,
        connect_timeout=3
    )
    print(f"Connected in {time.time()-t0:.2f}s")
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT COUNT(*) AS cnt FROM users")
    r = cur.fetchone()
    print(f"Users count: {r['cnt']}")
    conn.close()
except Exception as e:
    print(f"FAILED after {time.time()-t0:.2f}s: {type(e).__name__}: {e}")
