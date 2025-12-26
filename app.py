from flask import Flask, render_template, request, redirect, session, flash
from models import create_tables, get_db_connection
from datetime import date

app = Flask(__name__)
app.secret_key = "attendance_secret_key"

# ---------------- HOME ----------------
@app.route("/")
def home():
    return redirect("/login")

# ---------------- LOGIN ----------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = get_db_connection()
        cursor = conn.cursor()

        # -------- ADMIN LOGIN --------
        cursor.execute(
            "SELECT * FROM admin WHERE username=? AND password=?",
            (username, password)
        )
        admin = cursor.fetchone()

        if admin:
            session.clear()
            session["admin_username"] = admin["username"]
            conn.close()
            return redirect("/admin-dashboard")

        # -------- EMPLOYEE LOGIN --------
        cursor.execute("""
            SELECT * FROM employee
            WHERE (username=? OR email=? OR name=?)
            AND password=?
        """, (username, username, username, password))

        employee = cursor.fetchone()
        conn.close()

        if employee:
            session.clear()
            session["employee_id"] = employee["id"]
            session["employee_name"] = employee["name"]
            return redirect("/dashboard")

        flash("Invalid username or password")
        return redirect("/login")

    return render_template("login.html")

# ---------------- EMPLOYEE DASHBOARD ----------------
@app.route("/dashboard")
def dashboard():
    if "employee_id" not in session:
        return redirect("/login")

    emp_id = session["employee_id"]
    conn = get_db_connection()
    cursor = conn.cursor()

    # Fetch attendance records
    cursor.execute(
        "SELECT date, status FROM attendance WHERE employee_id=? ORDER BY date DESC",
        (emp_id,)
    )
    attendance_records = cursor.fetchall()

    # Fetch leave requests
    cursor.execute(
        "SELECT from_date, to_date, reason, status FROM leave_request WHERE employee_id=? ORDER BY from_date DESC",
        (emp_id,)
    )
    leave_requests = cursor.fetchall()
    conn.close()

    return render_template("dashboard.html",
                           name=session["employee_name"],
                           attendance_records=attendance_records,
                           leave_requests=leave_requests)

# ---------------- MARK ATTENDANCE ----------------
@app.route("/attendance", methods=["GET", "POST"])
def attendance():
    if "employee_id" not in session:
        return redirect("/login")

    if request.method == "POST":
        status = request.form["status"]
        today = date.today().isoformat()

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO attendance (employee_id, date, status) VALUES (?, ?, ?)",
            (session["employee_id"], today, status)
        )
        conn.commit()
        conn.close()

        if status.lower() == "absent":
            return redirect("/apply_leave")

        flash("Attendance marked successfully")
        return redirect("/dashboard")

    return render_template("attendance.html")

# ---------------- APPLY LEAVE ----------------
@app.route("/apply_leave", methods=["GET", "POST"])
def apply_leave():
    if "employee_id" not in session:
        return redirect("/login")

    if request.method == "POST":
        from_date = request.form["from_date"]
        to_date = request.form["to_date"]
        reason = request.form["reason"]

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO leave_request (employee_id, from_date, to_date, reason, status)
            VALUES (?, ?, ?, ?, 'Pending')
        """, (session["employee_id"], from_date, to_date, reason))
        conn.commit()
        conn.close()

        flash("Leave request submitted")
        return redirect("/dashboard")

    return render_template("apply_leave.html")

# ---------------- ADMIN DASHBOARD ----------------
@app.route("/admin-dashboard")
def admin_dashboard():
    if "admin_username" not in session:
        return redirect("/login")
    return render_template("admin_dashboard.html",
                           admin=session["admin_username"])

# ---------------- ADMIN VIEW ATTENDANCE ----------------
@app.route("/admin/view-attendance")
def admin_view_attendance():
    if "admin_username" not in session:
        return redirect("/login")

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT employee.name, attendance.date, attendance.status
        FROM attendance
        JOIN employee ON attendance.employee_id = employee.id
        ORDER BY attendance.date DESC
    """)
    records = cursor.fetchall()
    conn.close()

    return render_template("admin_view_attendance.html", records=records)

# ---------------- ADMIN VIEW LEAVE REQUESTS ----------------
@app.route("/admin/view-leave")
def admin_view_leave():
    if "admin_username" not in session:
        return redirect("/login")

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT leave_request.id,
               employee.name,
               leave_request.from_date,
               leave_request.to_date,
               leave_request.reason,
               leave_request.status
        FROM leave_request
        JOIN employee ON leave_request.employee_id = employee.id
        ORDER BY leave_request.status ASC, leave_request.from_date DESC
    """)
    leaves = cursor.fetchall()
    conn.close()

    return render_template("admin_view_leave.html", leaves=leaves)

# ---------------- APPROVE LEAVE ----------------
@app.route("/admin/approve-leave/<int:leave_id>")
def approve_leave(leave_id):
    if "admin_username" not in session:
        return redirect("/login")

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE leave_request SET status='Approved' WHERE id=?", (leave_id,))
    conn.commit()
    conn.close()

    flash("Leave request approved")
    return redirect("/admin/view-leave")

# ---------------- REJECT LEAVE ----------------
@app.route("/admin/reject-leave/<int:leave_id>")
def reject_leave(leave_id):
    if "admin_username" not in session:
        return redirect("/login")

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE leave_request SET status='Rejected' WHERE id=?", (leave_id,))
    conn.commit()
    conn.close()

    flash("Leave request rejected")
    return redirect("/admin/view-leave")

# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

# ---------------- MAIN ----------------
if __name__ == "__main__":
    create_tables()
    app.run(debug=True)
