import sqlite3
from models import get_db_connection

# List of employees to add: (username, name, email, password)
employees = [
    ("emp1", "Ravi", "ravi@gmail.com", "1234"),
    ("emp2", "Sita", "sita@gmail.com", "1234"),
    ("emp3", "Arjun", "arjun@gmail.com", "1234"),
    ("emp4", "Meena", "meena@gmail.com", "1234")
]

def add_employees():
    conn = get_db_connection()
    cursor = conn.cursor()

    for username, name, email, password in employees:
        # Check if employee already exists by username or email
        cursor.execute(
            "SELECT * FROM employee WHERE username=? OR email=?", 
            (username, email)
        )
        existing = cursor.fetchone()
        if existing:
            print(f"User already exists: {username} / {email}")
        else:
            cursor.execute(
                "INSERT INTO employee (username, name, email, password) VALUES (?, ?, ?, ?)",
                (username, name, email, password)
            )
            print(f"✅ Added employee: {username} / {email}")

    conn.commit()
    conn.close()
    print("All employees processed!")

if __name__ == "__main__":
    add_employees()
