import sqlite3
import os

# ---------------- DATABASE PATH ----------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, "attendance.db")

# ---------------- DATABASE CONNECTION ----------------
def get_db_connection():
    """
    Returns a SQLite connection with Row factory enabled
    so that rows can be accessed like dictionaries.
    """
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

# ---------------- CREATE TABLES ----------------
def create_tables():
    """
    Creates all required tables for the Attendance System
    if they do not exist already.
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    # ---------------- EMPLOYEE TABLE ----------------
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS employee (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        name TEXT NOT NULL,
        email TEXT UNIQUE,
        password TEXT NOT NULL,
        total_leaves INTEGER DEFAULT 10
    )
    """)

    # ---------------- ADMIN TABLE ----------------
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS admin (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL
    )
    """)

    # ---------------- ATTENDANCE TABLE ----------------
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS attendance (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        employee_id INTEGER NOT NULL,
        date TEXT NOT NULL,
        status TEXT NOT NULL,
        FOREIGN KEY(employee_id) REFERENCES employee(id)
    )
    """)

    # ---------------- LEAVE REQUEST TABLE ----------------
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS leave_request (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        employee_id INTEGER NOT NULL,
        from_date TEXT NOT NULL,
        to_date TEXT NOT NULL,
        reason TEXT NOT NULL,
        status TEXT DEFAULT 'Pending',   -- Pending, Approved, Rejected
        FOREIGN KEY(employee_id) REFERENCES employee(id)
    )
    """)

    conn.commit()
    conn.close()
