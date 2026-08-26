from functools import wraps
from datetime import datetime, date

from flask import Flask, render_template, request, redirect, jsonify, abort
from flask_login import (
    LoginManager, login_user, logout_user,
    login_required, UserMixin, current_user
)
from werkzeug.security import check_password_hash, generate_password_hash
from db import get_connection, init_db

app = Flask(__name__)
app.secret_key = "SECRET_KEY_CHANGE_ME"

login_manager = LoginManager(app)
login_manager.login_view = "login"

# ─── Column name discovery ───
COL_CACHE = {}
def discover_columns(table):
    """Query SHOW COLUMNS, return list of {name, type}."""
    key = f"_cols_{table}"
    if key not in COL_CACHE:
        try:
            conn = get_connection()
            cur = conn.cursor(dictionary=True)
            cur.execute(f"SHOW COLUMNS FROM {table}")
            COL_CACHE[key] = [{"name": r["Field"], "type": r["Type"].lower()} for r in cur.fetchall()]
            conn.close()
        except Exception:
            COL_CACHE[key] = []
    return COL_CACHE[key]

def discover_pk(table):
    """Find primary key column name using SHOW KEYS."""
    key = f"_pk_{table}"
    if key in COL_CACHE:
        return COL_CACHE[key]
    try:
        conn = get_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute(f"SHOW KEYS FROM {table} WHERE Key_name = 'PRIMARY'")
        row = cur.fetchone()
        conn.close()
        if row:
            COL_CACHE[key] = row["Column_name"]
            return COL_CACHE[key]
    except Exception:
        pass
    fallback = {"tickets": "TicketID", "projects": "ProjectID", "meetings": "MeetingID", "renewals": "RenewalID"}
    COL_CACHE[key] = fallback.get(table, "id")
    return COL_CACHE[key]

def guess_date_col(table, columns=None):
    """Find a column whose type contains 'date' or 'time'."""
    if columns is None:
        columns = discover_columns(table)
    for c in columns:
        if "date" in c["type"] or "time" in c["type"]:
            return c["name"]
    return None

def guess_text_col(table, columns=None):
    """Find a text/varchar column that is NOT the PK or date."""
    if columns is None:
        columns = discover_columns(table)
    pk = discover_pk(table)
    date_col = guess_date_col(table, columns)
    for c in columns:
        if c["name"] == pk or c["name"] == date_col or c["name"].lower() == "companyid":
            continue
        if "text" in c["type"] or "varchar" in c["type"] or "char" in c["type"]:
            return c["name"]
    return None

@app.template_filter("month_name")
def month_name_filter(m):
    import datetime
    return datetime.date(2000, int(m), 1).strftime("%B")

@app.context_processor
def inject_now():
    from datetime import datetime
    return {"now": datetime.now()}

# ────────────────────────── INIT ──────────────────────────
import threading, socket
_sock_timeout = socket.getdefaulttimeout()
socket.setdefaulttimeout(5)
def _init_db_async():
    try:
        init_db()
    except Exception as e:
        print(f"[DB Init Warning] {e}")
threading.Thread(target=_init_db_async, daemon=True).start()
socket.setdefaulttimeout(_sock_timeout)

# ────────────────────────── USER MODEL ──────────────────────────
class User(UserMixin):
    def __init__(self, id, username, role, fullname):
        self.id = id
        self.username = username
        self.role = role
        self.fullname = fullname

@login_manager.user_loader
def load_user(user_id):
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM users WHERE UserID=%s", (user_id,))
    u = cur.fetchone()
    conn.close()
    if u and u["IsActive"]:
        return User(u["UserID"], u["Username"], u["Role"], u["FullName"])
    return None

# ────────────────────────── PERMISSION DECORATORS ──────────────────────────
def role_required(*roles):
    def decorator(f):
        @wraps(f)
        def wrapped(*args, **kwargs):
            if current_user.role not in roles:
                abort(403)
            return f(*args, **kwargs)
        return wrapped
    return decorator

# ────────────────────────── HELPERS ──────────────────────────
def create_notification(user_id, message, link="#"):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO notifications (UserID, Message, Link) VALUES (%s,%s,%s)",
        (user_id, message, link)
    )
    conn.commit()
    conn.close()

def notify_all_admins(message, link="#"):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT UserID FROM users WHERE Role IN ('admin','manager') AND IsActive=1")
    for u in cur.fetchall():
        create_notification(u[0], message, link)
    conn.close()

def base_filtered_list(table, join_clause, alias, template, extra_selects=None):
    """Generic filtered list — discovers columns by TYPE automatically.
    join_clause: extra SQL joins (e.g. "LEFT JOIN status s ON ...")
    extra_selects: list of (table_alias, column_name, alias_name)
    """
    pk = discover_pk(table)
    cols = discover_columns(table)
    extra_sels = extra_selects or []
    company = request.args.get("company")
    status = request.args.get("status")
    params = []

    date_col = guess_date_col(table, cols)
    text_col = guess_text_col(table, cols)

    sel = [f"{alias}.{pk} AS _pk"]
    if date_col:
        sel.append(f"{alias}.{date_col} AS _date")
    if text_col:
        sel.append(f"{alias}.{text_col} AS _text")
    sel.append("c.CompanyName")
    sel.append("s.StatusName")

    for ja, jc, aname in extra_sels:
        sel.append(f"{ja}.{jc} AS _{aname}")

    query = f"SELECT {', '.join(sel)} FROM {table} {alias} JOIN companies c ON {alias}.CompanyID=c.CompanyID LEFT JOIN status s ON {alias}.StatusID=s.StatusID {join_clause}"
    conds = []
    if company:
        conds.append("c.CompanyID=%s")
        params.append(company)
    if status:
        conds.append("s.StatusID=%s")
        params.append(status)

    df = request.args.get("date_from")
    dt = request.args.get("date_to")
    if df and date_col:
        conds.append(f"{alias}.{date_col} >= %s")
        params.append(df)
    if dt and date_col:
        conds.append(f"{alias}.{date_col} <= %s")
        params.append(dt)

    if conds:
        query += " WHERE " + " AND ".join(conds)

    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute(query, params)
    raw = cur.fetchall()
    cur.execute("SELECT CompanyID, CompanyName FROM companies")
    companies = cur.fetchall()
    cur.execute("SELECT StatusID, StatusName FROM status")
    statuses = cur.fetchall()
    conn.close()

    rows = []
    for r in raw:
        row = {"id": r["_pk"], "date": r.get("_date", ""), "description": r.get("_text", ""),
               "CompanyName": r["CompanyName"], "StatusName": r.get("StatusName", "")}
        for _, _, aname in extra_sels:
            row[aname] = r.get(f"_{aname}", "")
        rows.append(row)

    return render_template(template,
        rows=rows, companies=companies, statuses=statuses,
        date_from=df or "", date_to=dt or "",
        sel_company=company or "", sel_status=status or "",
        pk_name="id")

# ────────────────────────── AUTH ──────────────────────────
@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        try:
            import mysql.connector, socket
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(3)
            result = sock.connect_ex(('127.0.0.1', 33061))
            sock.close()
            if result != 0:
                error = f"Cannot reach MySQL on port 33061 (code {result})"
                return render_template("auth/login.html", error=error)
            conn = mysql.connector.connect(
                host="127.0.0.1", user="root",
                password="Lattaptan@111",
                database="dailyworkdb", port=33061,
                connect_timeout=5
            )
            cur = conn.cursor(dictionary=True)
            cur.execute("SELECT * FROM users WHERE Username=%s", (request.form["username"],))
            u = cur.fetchone()
            if not u:
                cur.execute("SELECT COUNT(*) AS cnt FROM users")
                if cur.fetchone()["cnt"] == 0:
                    cur.execute("""
                        INSERT INTO users (Username, PasswordHash, FullName, Email, Role, IsActive)
                        VALUES (%s,%s,%s,%s,%s,1)
                    """, ("admin", generate_password_hash("admin123"), "Administrator", "admin@example.com", "admin"))
                    conn.commit()
                    cur.execute("SELECT * FROM users WHERE Username=%s", (request.form["username"],))
                    u = cur.fetchone()
            conn.close()
            if u and u["IsActive"] and check_password_hash(u["PasswordHash"], request.form["password"]):
                login_user(User(u["UserID"], u["Username"], u["Role"], u["FullName"]))
                return redirect("/dashboard")
        except Exception as ex:
            import traceback
            traceback.print_exc()
            error = f"Error: {ex}"
        if not error:
            error = "Invalid username or password"
    return render_template("auth/login.html", error=error)

@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect("/login")

# ────────────────────────── DASHBOARD ──────────────────────────
@app.route("/")
@login_required
def home():
    return redirect("/dashboard")

@app.route("/dashboard")
@login_required
def dashboard():
    conn = get_connection()
    cur = conn.cursor(dictionary=True)

    stats = {}
    for t in ["tickets", "projects", "meetings", "renewals"]:
        cur.execute(f"SELECT COUNT(*) AS cnt FROM {t}")
        stats[t] = cur.fetchone()["cnt"]

    # Monthly data for charts
    from datetime import datetime
    year = datetime.now().year
    monthly = {}
    for t in ["tickets", "projects", "meetings", "renewals"]:
        dcol = guess_date_col(t)
        if not dcol:
            continue
        cur.execute(f"""
            SELECT MONTH({dcol}) AS m, COUNT(*) AS cnt
            FROM {t} WHERE YEAR({dcol}) = %s
            GROUP BY m ORDER BY m
        """, (year,))
        monthly[t] = cur.fetchall()

    months_labels = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
    chart_data = {t: [0]*12 for t in ["tickets","projects","meetings","renewals"]}
    for t in ["tickets","projects","meetings","renewals"]:
        for row in monthly[t]:
            chart_data[t][row["m"]-1] = row["cnt"]

    cur.execute("SELECT COUNT(*) AS cnt FROM companies")
    companies_count = cur.fetchone()["cnt"]

    # Recent items (dynamic column discovery)
    pkt = discover_pk("tickets"); dtc = guess_date_col("tickets"); txc = guess_text_col("tickets")
    cur.execute(f"SELECT 'ticket' AS type, {pkt} AS id, {dtc or 'id'} AS d, {txc or 'id'} AS descr FROM tickets ORDER BY CreatedAt DESC LIMIT 5")
    recent_tickets = cur.fetchall()

    pkp = discover_pk("projects"); dpc = guess_date_col("projects"); tpc = guess_text_col("projects")
    cur.execute(f"SELECT 'project' AS type, {pkp} AS id, {dpc or 'id'} AS d, {tpc or 'id'} AS descr FROM projects ORDER BY CreatedAt DESC LIMIT 5")
    recent_projects = cur.fetchall()

    pkm = discover_pk("meetings"); dmc = guess_date_col("meetings"); tmc = guess_text_col("meetings")
    cur.execute(f"SELECT 'meeting' AS type, {pkm} AS id, {dmc or 'id'} AS d, {tmc or 'id'} AS descr FROM meetings ORDER BY CreatedAt DESC LIMIT 5")
    recent_meetings = cur.fetchall()

    pkr = discover_pk("renewals"); drc = guess_date_col("renewals"); trc = guess_text_col("renewals")
    cur.execute(f"SELECT 'renewal' AS type, {pkr} AS id, {drc or 'id'} AS d, {trc or 'id'} AS descr FROM renewals ORDER BY CreatedAt DESC LIMIT 5")
    recent_renewals = cur.fetchall()

    conn.close()

    return render_template("dashboard/index.html",
        stats=stats,
        months_labels=months_labels,
        chart_data=chart_data,
        companies_count=companies_count,
        recent_tickets=recent_tickets,
        recent_projects=recent_projects,
        recent_meetings=recent_meetings,
        recent_renewals=recent_renewals)

# ────────────────────────── COMPANIES CRUD ──────────────────────────
@app.route("/companies")
@login_required
@role_required("admin","manager","user")
def companies():
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM companies ORDER BY CompanyName")
    rows = cur.fetchall()
    conn.close()
    return render_template("companies/list.html", rows=rows)

@app.route("/companies/add", methods=["GET","POST"])
@login_required
@role_required("admin","manager")
def add_company():
    if request.method == "POST":
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO companies (CompanyName, Phone, Email, Address)
            VALUES (%s,%s,%s,%s)
        """, (
            request.form["name"],
            request.form.get("phone",""),
            request.form.get("email",""),
            request.form.get("address","")
        ))
        conn.commit()
        conn.close()
        notify_all_admins(f"New company added: {request.form['name']}", "/companies")
        return redirect("/companies")
    return render_template("companies/form.html", row=None)

@app.route("/companies/edit/<int:id>", methods=["GET","POST"])
@login_required
@role_required("admin","manager")
def edit_company(id):
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    if request.method == "POST":
        cur.execute("""
            UPDATE companies SET CompanyName=%s, Phone=%s, Email=%s, Address=%s
            WHERE CompanyID=%s
        """, (
            request.form["name"],
            request.form.get("phone",""),
            request.form.get("email",""),
            request.form.get("address",""),
            id
        ))
        conn.commit()
        conn.close()
        return redirect("/companies")
    cur.execute("SELECT * FROM companies WHERE CompanyID=%s", (id,))
    row = cur.fetchone()
    conn.close()
    return render_template("companies/form.html", row=row)

@app.route("/companies/delete/<int:id>")
@login_required
@role_required("admin")
def delete_company(id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM companies WHERE CompanyID=%s", (id,))
    conn.commit()
    conn.close()
    return redirect("/companies")

# ────────────────────────── TICKETS CRUD ──────────────────────────
@app.route("/tickets")
@login_required
def tickets():
    return base_filtered_list("tickets", "", "t", "tickets/list.html")

@app.route("/tickets/add", methods=["GET","POST"])
@login_required
def add_ticket():
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    if request.method == "POST":
        cur.execute("""
            INSERT INTO tickets (TicketDate, CompanyID, StatusID, TaskDescription)
            VALUES (%s,%s,%s,%s)
        """, (request.form["date"], request.form["company"], request.form["status"], request.form["task"]))
        conn.commit()
        conn.close()
        notify_all_admins(f"New ticket created by {current_user.fullname or current_user.username}", "/tickets")
        return redirect("/tickets")
    cur.execute("SELECT CompanyID, CompanyName FROM companies")
    companies = cur.fetchall()
    cur.execute("SELECT StatusID, StatusName FROM status")
    statuses = cur.fetchall()
    conn.close()
    return render_template("tickets/form.html", ticket=None, companies=companies, statuses=statuses)

@app.route("/tickets/edit/<int:id>", methods=["GET","POST"])
@login_required
@role_required("admin","manager","user")
def edit_ticket(id):
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    if request.method == "POST":
        cur.execute("""
            UPDATE tickets SET TicketDate=%s, CompanyID=%s, StatusID=%s, TaskDescription=%s
            WHERE TicketID=%s
        """, (request.form["date"], request.form["company"], request.form["status"], request.form["task"], id))
        conn.commit()
        conn.close()
        return redirect("/tickets")
    cur.execute("SELECT * FROM tickets WHERE TicketID=%s", (id,))
    ticket = cur.fetchone()
    cur.execute("SELECT CompanyID, CompanyName FROM companies")
    companies = cur.fetchall()
    cur.execute("SELECT StatusID, StatusName FROM status")
    statuses = cur.fetchall()
    conn.close()
    return render_template("tickets/form.html", ticket=ticket, companies=companies, statuses=statuses)

@app.route("/tickets/delete/<int:id>")
@login_required
@role_required("admin","manager")
def delete_ticket(id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM tickets WHERE TicketID=%s", (id,))
    conn.commit()
    conn.close()
    return redirect("/tickets")

# ────────────────────────── PROJECTS CRUD ──────────────────────────
@app.route("/projects")
@login_required
def projects():
    return base_filtered_list("projects", "", "p", "projects/list.html")

@app.route("/projects/add", methods=["GET","POST"])
@login_required
def add_project():
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    if request.method == "POST":
        cur.execute("""
            INSERT INTO projects (ProjectDate, CompanyID, StatusID, ProjectDescription)
            VALUES (%s,%s,%s,%s)
        """, (request.form["date"], request.form["company"], request.form.get("status", 1), request.form["description"]))
        conn.commit()
        conn.close()
        notify_all_admins(f"New project added by {current_user.fullname or current_user.username}", "/projects")
        return redirect("/projects")
    cur.execute("SELECT CompanyID, CompanyName FROM companies")
    companies = cur.fetchall()
    cur.execute("SELECT StatusID, StatusName FROM status")
    statuses = cur.fetchall()
    conn.close()
    return render_template("projects/form.html", row=None, companies=companies, statuses=statuses)

@app.route("/projects/edit/<int:id>", methods=["GET","POST"])
@login_required
@role_required("admin","manager","user")
def edit_project(id):
    pk = discover_pk("projects")
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    if request.method == "POST":
        cur.execute(f"""
            UPDATE projects SET ProjectDate=%s, CompanyID=%s, StatusID=%s, ProjectDescription=%s
            WHERE {pk}=%s
        """, (request.form["date"], request.form["company"], request.form.get("status", 1), request.form["description"], id))
        conn.commit()
        conn.close()
        return redirect("/projects")
    cur.execute(f"SELECT * FROM projects WHERE {pk}=%s", (id,))
    row = cur.fetchone()
    cur.execute("SELECT CompanyID, CompanyName FROM companies")
    companies = cur.fetchall()
    cur.execute("SELECT StatusID, StatusName FROM status")
    statuses = cur.fetchall()
    conn.close()
    return render_template("projects/form.html", row=row, companies=companies, statuses=statuses)

@app.route("/projects/delete/<int:id>")
@login_required
@role_required("admin","manager")
def delete_project(id):
    pk = discover_pk("projects")
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(f"DELETE FROM projects WHERE {pk}=%s", (id,))
    conn.commit()
    conn.close()
    return redirect("/projects")

# ────────────────────────── MEETINGS CRUD ──────────────────────────
@app.route("/meetings")
@login_required
def meetings():
    return base_filtered_list("meetings", "", "m", "meetings/list.html")

@app.route("/meetings/add", methods=["GET","POST"])
@login_required
def add_meeting():
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    if request.method == "POST":
        cur.execute("""
            INSERT INTO meetings (MeetingDate, CompanyID, StatusID, MeetingIssue)
            VALUES (%s,%s,%s,%s)
        """, (request.form["date"], request.form["company"], request.form.get("status", 1), request.form["topic"]))
        conn.commit()
        conn.close()
        notify_all_admins(f"New meeting scheduled by {current_user.fullname or current_user.username}", "/meetings")
        return redirect("/meetings")
    cur.execute("SELECT CompanyID, CompanyName FROM companies")
    companies = cur.fetchall()
    cur.execute("SELECT StatusID, StatusName FROM status")
    statuses = cur.fetchall()
    conn.close()
    return render_template("meetings/form.html", row=None, companies=companies, statuses=statuses)

@app.route("/meetings/edit/<int:id>", methods=["GET","POST"])
@login_required
@role_required("admin","manager","user")
def edit_meeting(id):
    pk = discover_pk("meetings")
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    if request.method == "POST":
        cur.execute(f"""
            UPDATE meetings SET MeetingDate=%s, CompanyID=%s, StatusID=%s, MeetingIssue=%s
            WHERE {pk}=%s
        """, (request.form["date"], request.form["company"], request.form.get("status", 1), request.form["topic"], id))
        conn.commit()
        conn.close()
        return redirect("/meetings")
    cur.execute(f"SELECT * FROM meetings WHERE {pk}=%s", (id,))
    row = cur.fetchone()
    cur.execute("SELECT CompanyID, CompanyName FROM companies")
    companies = cur.fetchall()
    cur.execute("SELECT StatusID, StatusName FROM status")
    statuses = cur.fetchall()
    conn.close()
    return render_template("meetings/form.html", row=row, companies=companies, statuses=statuses)

@app.route("/meetings/delete/<int:id>")
@login_required
@role_required("admin","manager")
def delete_meeting(id):
    pk = discover_pk("meetings")
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(f"DELETE FROM meetings WHERE {pk}=%s", (id,))
    conn.commit()
    conn.close()
    return redirect("/meetings")

# ────────────────────────── RENEWALS CRUD ──────────────────────────
@app.route("/renewal")
@login_required
def renewal():
    return base_filtered_list("renewals", "", "r", "renewal/list.html")

@app.route("/renewal/add", methods=["GET","POST"])
@login_required
def add_renewal():
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    if request.method == "POST":
        cur.execute("""
            INSERT INTO renewals (RenewalDate, CompanyID, StatusID, Notes)
            VALUES (%s,%s,%s,%s)
        """, (request.form["date"], request.form["company"], request.form.get("status", 1), request.form["notes"]))
        conn.commit()
        conn.close()
        notify_all_admins(f"New renewal recorded by {current_user.fullname or current_user.username}", "/renewal")
        return redirect("/renewal")
    cur.execute("SELECT CompanyID, CompanyName FROM companies")
    companies = cur.fetchall()
    cur.execute("SELECT StatusID, StatusName FROM status")
    statuses = cur.fetchall()
    conn.close()
    return render_template("renewal/form.html", row=None, companies=companies, statuses=statuses)

@app.route("/renewal/edit/<int:id>", methods=["GET","POST"])
@login_required
@role_required("admin","manager","user")
def edit_renewal(id):
    pk = discover_pk("renewals")
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    if request.method == "POST":
        cur.execute(f"""
            UPDATE renewals SET RenewalDate=%s, CompanyID=%s, StatusID=%s, Notes=%s
            WHERE {pk}=%s
        """, (request.form["date"], request.form["company"], request.form.get("status", 1), request.form["notes"], id))
        conn.commit()
        conn.close()
        return redirect("/renewal")
    cur.execute(f"SELECT * FROM renewals WHERE {pk}=%s", (id,))
    row = cur.fetchone()
    cur.execute("SELECT CompanyID, CompanyName FROM companies")
    companies = cur.fetchall()
    cur.execute("SELECT StatusID, StatusName FROM status")
    statuses = cur.fetchall()
    conn.close()
    return render_template("renewal/form.html", row=row, companies=companies, statuses=statuses)

@app.route("/renewal/delete/<int:id>")
@login_required
@role_required("admin","manager")
def delete_renewal(id):
    pk = discover_pk("renewals")
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(f"DELETE FROM renewals WHERE {pk}=%s", (id,))
    conn.commit()
    conn.close()
    return redirect("/renewal")

# ────────────────────────── USERS MANAGEMENT (ADMIN) ──────────────────────────
@app.route("/users")
@login_required
@role_required("admin")
def users():
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT UserID, Username, FullName, Email, Role, IsActive, CreatedAt FROM users")
    rows = cur.fetchall()
    conn.close()
    return render_template("users/list.html", rows=rows)

@app.route("/users/add", methods=["GET","POST"])
@login_required
@role_required("admin")
def add_user():
    if request.method == "POST":
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO users (Username, PasswordHash, FullName, Email, Role, IsActive)
            VALUES (%s,%s,%s,%s,%s,%s)
        """, (
            request.form["username"],
            generate_password_hash(request.form["password"]),
            request.form["fullname"],
            request.form["email"],
            request.form["role"],
            1
        ))
        conn.commit()
        conn.close()
        return redirect("/users")
    return render_template("users/form.html", row=None)

@app.route("/users/edit/<int:id>", methods=["GET","POST"])
@login_required
@role_required("admin")
def edit_user(id):
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    if request.method == "POST":
        pw = request.form.get("password")
        if pw:
            cur.execute("""
                UPDATE users SET Username=%s, PasswordHash=%s, FullName=%s, Email=%s, Role=%s, IsActive=%s
                WHERE UserID=%s
            """, (
                request.form["username"],
                generate_password_hash(pw),
                request.form["fullname"],
                request.form["email"],
                request.form["role"],
                1 if request.form.get("isactive") else 0,
                id
            ))
        else:
            cur.execute("""
                UPDATE users SET Username=%s, FullName=%s, Email=%s, Role=%s, IsActive=%s
                WHERE UserID=%s
            """, (
                request.form["username"],
                request.form["fullname"],
                request.form["email"],
                request.form["role"],
                1 if request.form.get("isactive") else 0,
                id
            ))
        conn.commit()
        conn.close()
        return redirect("/users")
    cur.execute("SELECT * FROM users WHERE UserID=%s", (id,))
    row = cur.fetchone()
    conn.close()
    return render_template("users/form.html", row=row)

@app.route("/users/delete/<int:id>")
@login_required
@role_required("admin")
def delete_user(id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM users WHERE UserID=%s", (id,))
    conn.commit()
    conn.close()
    return redirect("/users")

# ────────────────────────── NOTIFICATIONS API ──────────────────────────
@app.route("/api/notifications")
@login_required
def api_notifications():
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("""
        SELECT NotificationID, Message, Link, IsRead,
               DATE_FORMAT(CreatedAt, '%%Y-%%m-%%d %%H:%%i') AS CreatedAt
        FROM notifications WHERE UserID=%s
        ORDER BY CreatedAt DESC LIMIT 20
    """, (current_user.id,))
    notifs = cur.fetchall()
    cur.execute("SELECT COUNT(*) AS cnt FROM notifications WHERE UserID=%s AND IsRead=0", (current_user.id,))
    unread = cur.fetchone()["cnt"]
    conn.close()
    return jsonify({"notifications": notifs, "unread": unread})

@app.route("/api/notifications/read/<int:id>")
@login_required
def api_notification_read(id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("UPDATE notifications SET IsRead=1 WHERE NotificationID=%s AND UserID=%s", (id, current_user.id))
    conn.commit()
    conn.close()
    return jsonify({"ok": True})

@app.route("/api/notifications/read-all")
@login_required
def api_notifications_read_all():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("UPDATE notifications SET IsRead=1 WHERE UserID=%s", (current_user.id,))
    conn.commit()
    conn.close()
    return jsonify({"ok": True})

# ────────────────────────── MONTHLY COMPARISON ──────────────────────────
@app.route("/comparison")
@login_required
def comparison():
    return render_template("comparison/index.html")

@app.route("/api/comparison")
@login_required
def api_comparison():
    m1 = request.args.get("m1")
    m2 = request.args.get("m2")
    y = request.args.get("y", datetime.now().year)
    if not m1 or not m2:
        return jsonify({"error": "Select two months"}), 400

    conn = get_connection()
    cur = conn.cursor(dictionary=True)

    tables = {
        "tickets": "TicketDate",
        "projects": "ProjectDate",
        "meetings": "MeetingDate",
        "renewals": "RenewalDate"
    }

    result = {}
    for tname, dcol in tables.items():
        cur.execute(f"""
            SELECT COUNT(*) AS cnt FROM {tname}
            WHERE YEAR({dcol}) = %s AND MONTH({dcol}) = %s
        """, (y, m1))
        c1 = cur.fetchone()["cnt"]
        cur.execute(f"""
            SELECT COUNT(*) AS cnt FROM {tname}
            WHERE YEAR({dcol}) = %s AND MONTH({dcol}) = %s
        """, (y, m2))
        c2 = cur.fetchone()["cnt"]
        result[tname] = {"month1": c1, "month2": c2}

    # Company-wise comparison
    cur.execute(f"""
        SELECT c.CompanyName,
               SUM(CASE WHEN MONTH(t.TicketDate)=%s THEN 1 ELSE 0 END) AS m1,
               SUM(CASE WHEN MONTH(t.TicketDate)=%s THEN 1 ELSE 0 END) AS m2
        FROM tickets t JOIN companies c ON t.CompanyID=c.CompanyID
        WHERE YEAR(t.TicketDate)=%s
        GROUP BY c.CompanyName
    """, (m1, m2, y))
    company_tickets = cur.fetchall()

    conn.close()
    return jsonify({
        "months": {
            "m1": datetime(int(y), int(m1), 1).strftime("%B"),
            "m2": datetime(int(y), int(m2), 1).strftime("%B")
        },
        "data": result,
        "company_tickets": company_tickets
    })

# ────────────────────────── RUN ──────────────────────────
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
    #app.run(debug=True)
