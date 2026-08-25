import mysql.connector
from werkzeug.security import generate_password_hash

def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Lattaptan@111",
        database="dailyworkdb",
        port=33061
    )

def init_db():
    conn = get_connection()
    cur = conn.cursor(dictionary=True)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS companies (
            CompanyID INT AUTO_INCREMENT PRIMARY KEY,
            CompanyName VARCHAR(200) NOT NULL,
            Phone VARCHAR(50),
            Email VARCHAR(100),
            Address TEXT,
            CreatedAt DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Migrate existing companies table — add columns if missing
    try:
        cur.execute("ALTER TABLE companies ADD COLUMN Phone VARCHAR(50) AFTER CompanyName")
    except Exception:
        pass
    try:
        cur.execute("ALTER TABLE companies ADD COLUMN Email VARCHAR(100) AFTER Phone")
    except Exception:
        pass
    try:
        cur.execute("ALTER TABLE companies ADD COLUMN Address TEXT AFTER Email")
    except Exception:
        pass
    try:
        cur.execute("ALTER TABLE companies ADD COLUMN CreatedAt DATETIME DEFAULT CURRENT_TIMESTAMP AFTER Address")
    except Exception:
        pass

    cur.execute("""
        CREATE TABLE IF NOT EXISTS status (
            StatusID INT AUTO_INCREMENT PRIMARY KEY,
            StatusName VARCHAR(50) NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            UserID INT AUTO_INCREMENT PRIMARY KEY,
            Username VARCHAR(50) NOT NULL UNIQUE,
            PasswordHash VARCHAR(255) NOT NULL,
            FullName VARCHAR(100),
            Email VARCHAR(100),
            Role VARCHAR(20) DEFAULT 'user',
            IsActive TINYINT(1) DEFAULT 1,
            CreatedAt DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Migrate existing users table
    try:
        cur.execute("ALTER TABLE users ADD COLUMN FullName VARCHAR(100) AFTER PasswordHash")
    except Exception:
        pass
    try:
        cur.execute("ALTER TABLE users ADD COLUMN Email VARCHAR(100) AFTER FullName")
    except Exception:
        pass
    try:
        cur.execute("ALTER TABLE users MODIFY COLUMN Role VARCHAR(20) DEFAULT 'user'")
    except Exception:
        pass
    try:
        cur.execute("ALTER TABLE users ADD COLUMN IsActive TINYINT(1) DEFAULT 1 AFTER Role")
    except Exception:
        pass
    try:
        cur.execute("ALTER TABLE users ADD COLUMN CreatedAt DATETIME DEFAULT CURRENT_TIMESTAMP AFTER IsActive")
    except Exception:
        pass
    try:
        cur.execute("UPDATE users SET IsActive=1 WHERE IsActive IS NULL")
    except Exception:
        pass

    # ── Ensure all tables exist with correct columns ──
    table_defs = {
        "projects": {
            "pk": "ProjectID INT AUTO_INCREMENT PRIMARY KEY",
            "cols": [
                ("ProjectDate", "DATE NOT NULL"),
                ("CompanyID", "INT NOT NULL"),
                ("StatusID", "INT"),
                ("ProjectDescription", "TEXT"),
            ]
        },
        "meetings": {
            "pk": "MeetingID INT AUTO_INCREMENT PRIMARY KEY",
            "cols": [
                ("MeetingDate", "DATE NOT NULL"),
                ("CompanyID", "INT NOT NULL"),
                ("StatusID", "INT"),
                ("MeetingIssue", "TEXT"),
            ]
        },
        "renewals": {
            "pk": "RenewalID INT AUTO_INCREMENT PRIMARY KEY",
            "cols": [
                ("RenewalDate", "DATE NOT NULL"),
                ("CompanyID", "INT NOT NULL"),
                ("StatusID", "INT"),
                ("Notes", "TEXT"),
            ]
        },
        "tickets": {
            "pk": "TicketID INT AUTO_INCREMENT PRIMARY KEY",
            "cols": [
                ("TicketDate", "DATE NOT NULL"),
                ("CompanyID", "INT NOT NULL"),
                ("StatusID", "INT"),
                ("TaskDescription", "TEXT"),
            ]
        }
    }

    for tbl, defn in table_defs.items():
        col_defs = ", ".join(f"{c[0]} {c[1]}" for c in defn["cols"])
        cur.execute(f"""
            CREATE TABLE IF NOT EXISTS {tbl} (
                {defn['pk']},
                {col_defs},
                CreatedAt DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (CompanyID) REFERENCES companies(CompanyID) ON DELETE CASCADE,
                FOREIGN KEY (StatusID) REFERENCES status(StatusID) ON DELETE SET NULL
            )
        """)

        for col_name, col_type in defn["cols"]:
            try:
                cur.execute(f"ALTER TABLE {tbl} ADD COLUMN {col_name} {col_type}")
            except Exception:
                pass
        try:
            cur.execute(f"ALTER TABLE {tbl} ADD COLUMN CreatedAt DATETIME DEFAULT CURRENT_TIMESTAMP")
        except Exception:
            pass

    cur.execute("""
        CREATE TABLE IF NOT EXISTS notifications (
            NotificationID INT AUTO_INCREMENT PRIMARY KEY,
            UserID INT NOT NULL,
            Message TEXT NOT NULL,
            Link VARCHAR(255),
            IsRead TINYINT(1) DEFAULT 0,
            CreatedAt DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (UserID) REFERENCES users(UserID) ON DELETE CASCADE
        )
    """)

    # Migrate existing notifications table — add columns if missing
    try:
        cur.execute("ALTER TABLE notifications ADD COLUMN UserID INT AFTER NotificationID")
    except Exception:
        pass
    try:
        cur.execute("ALTER TABLE notifications ADD COLUMN Link VARCHAR(255) AFTER Message")
    except Exception:
        pass
    try:
        cur.execute("ALTER TABLE notifications ADD COLUMN IsRead TINYINT(1) DEFAULT 0 AFTER Link")
    except Exception:
        pass
    try:
        cur.execute("ALTER TABLE notifications ADD COLUMN CreatedAt DATETIME DEFAULT CURRENT_TIMESTAMP AFTER IsRead")
    except Exception:
        pass

    cur.execute("SELECT COUNT(*) AS cnt FROM status")
    if cur.fetchone()["cnt"] == 0:
        for s in ["Open", "In Progress", "Completed", "On Hold"]:
            cur.execute("INSERT INTO status (StatusName) VALUES (%s)", (s,))

    cur.execute("SELECT COUNT(*) AS cnt FROM users WHERE Username='admin'")
    if cur.fetchone()["cnt"] == 0:
        cur.execute("""
            INSERT INTO users (Username, PasswordHash, FullName, Email, Role)
            VALUES (%s,%s,%s,%s,%s)
        """, ("admin", generate_password_hash("admin123"), "Administrator", "admin@example.com", "admin"))

    conn.commit()
    conn.close()
