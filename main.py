import sqlite3
from datetime import datetime,timedelta
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

DB_FILE = Path(__file__).with_name("attendance.db")
DATE_FORMAT = "%Y-%m-%d"


def connect():
    conn = sqlite3.connect(DB_FILE)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def setup_database():
    with connect() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS departments (
            department_id INTEGER PRIMARY KEY AUTOINCREMENT,
            department_name TEXT NOT NULL UNIQUE
        );

        CREATE TABLE IF NOT EXISTS employees (
            employee_id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_name TEXT NOT NULL,
            department_id INTEGER NOT NULL,
            joining_date TEXT NOT NULL,
            FOREIGN KEY (department_id) REFERENCES departments(department_id)
        );

        CREATE TABLE IF NOT EXISTS attendance (
            attendance_id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_id INTEGER NOT NULL,
            attendance_date TEXT NOT NULL,
            status TEXT NOT NULL CHECK(status IN ('Present', 'Absent', 'Leave')),
            UNIQUE(employee_id, attendance_date),
            FOREIGN KEY (employee_id) REFERENCES employees(employee_id)
        );

        CREATE TABLE IF NOT EXISTS leave_records (
            leave_id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_id INTEGER NOT NULL,
            start_date TEXT NOT NULL,
            end_date TEXT NOT NULL,
            leave_type TEXT NOT NULL,
            approval_status TEXT NOT NULL CHECK(approval_status IN ('Pending', 'Approved', 'Rejected')),
            CHECK(end_date >= start_date),
            FOREIGN KEY (employee_id) REFERENCES employees(employee_id)
        );
        """)
        # Add starter departments only when the table is empty.
        count = conn.execute("SELECT COUNT(*) FROM departments").fetchone()[0]
        if count == 0:
            conn.executemany(
                "INSERT INTO departments(department_name) VALUES (?)",
                [("HR",), ("IT",), ("Finance",), ("Sales",)]
            )


def valid_date(value):
    try:
        datetime.strptime(value, DATE_FORMAT)
        return True
    except ValueError:
        return False


def ask_date(prompt):
    while True:
        value = input(prompt).strip()
        if valid_date(value):
            return value
        print("Invalid date. Use YYYY-MM-DD format, for example 2026-12-25.")


def list_departments():
    with connect() as conn:
        rows = conn.execute(
            "SELECT department_id, department_name FROM departments ORDER BY department_id"
        ).fetchall()
    print("\nDEPARTMENTS")
    for row in rows:
        print(f"{row[0]}. {row[1]}")
    return rows


def add_department():
    name = input("Department name: ").strip()
    if not name:
        print("Department name cannot be empty.")
        return
    try:
        with connect() as conn:
            conn.execute("INSERT INTO departments(department_name) VALUES (?)", (name,))
        print("Department added.")
    except sqlite3.IntegrityError:
        print("That department already exists.")


def add_employee():
    name = input("Employee name: ").strip()
    if not name:
        print("Employee name cannot be empty.")
        return
    departments = list_departments()
    if not departments:
        print("Add a department first.")
        return
    try:
        dept_id = int(input("Enter department ID: "))
    except ValueError:
        print("Department ID must be a number.")
        return
    if dept_id not in [d[0] for d in departments]:
        print("Department ID not found.")
        return
    joining_date = ask_date("Joining date (YYYY-MM-DD): ")
    with connect() as conn:
        conn.execute(
            """INSERT INTO employees(employee_name, department_id, joining_date)
               VALUES (?, ?, ?)""",
            (name, dept_id, joining_date)
        )
        employee_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
    print(f"Employee added successfully. Employee ID: {employee_id}")


def list_employees():
    with connect() as conn:
        df = pd.read_sql_query("""
            SELECT e.employee_id, e.employee_name, d.department_name, e.joining_date
            FROM employees e
            JOIN departments d ON e.department_id = d.department_id
            ORDER BY e.employee_id
        """, conn)
    if df.empty:
        print("No employees found.")
    else:
        print("\nEMPLOYEE LIST")
        print(df.to_string(index=False))


def mark_attendance():
    try:
        employee_id = int(input("Employee ID: "))
    except ValueError:
        print("Employee ID must be a number.")
        return
    attendance_date = ask_date("Attendance date (YYYY-MM-DD): ")
    status = input("Status (Present/Absent/Leave): ").strip().title()
    if status not in {"Present", "Absent", "Leave"}:
        print("Status must be Present, Absent, or Leave.")
        return
    try:
        with connect() as conn:
            conn.execute("""
                INSERT INTO attendance(employee_id, attendance_date, status)
                VALUES (?, ?, ?)
                ON CONFLICT(employee_id, attendance_date)
                DO UPDATE SET status = excluded.status
            """, (employee_id, attendance_date, status))
        print("Attendance saved.")
    except sqlite3.IntegrityError:
        print("Employee ID not found.")



def record_leave():
    try:
        employee_id = int(input("Employee ID: "))
    except ValueError:
        print("Employee ID must be a number.")
        return

    start_date = ask_date("Leave start date (YYYY-MM-DD): ")
    end_date = ask_date("Leave end date (YYYY-MM-DD): ")

    if end_date < start_date:
        print("End date cannot be before start date.")
        return

    leave_type = input("Leave type (Casual/Sick/Other): ").strip().title() or "Other"

    approval = input("Approval status (Pending/Approved/Rejected): ").strip().title()

    if approval not in {"Pending", "Approved", "Rejected"}:
        print("Approval status must be Pending, Approved, or Rejected.")
        return

    try:
        with connect() as conn:
            conn.execute("""
                INSERT INTO leave_records
                (employee_id, start_date, end_date, leave_type, approval_status)
                VALUES (?, ?, ?, ?, ?)
            """, (employee_id, start_date, end_date, leave_type, approval))

            if approval == "Approved":
                current_date = start_date

                while current_date <= end_date:
                    conn.execute("""
                        INSERT INTO attendance
                        (employee_id, attendance_date, status)
                        VALUES (?, ?, 'Leave')
                        ON CONFLICT(employee_id, attendance_date)
                        DO UPDATE SET status = 'Leave'
                    """, (employee_id, current_date))

                    current_date = (
                        datetime.strptime(current_date, "%Y-%m-%d")
                        + timedelta(days=1)
                    ).strftime("%Y-%m-%d")

        print("Leave record saved successfully.")

        if approval == "Approved":
            print("Approved leave updated in attendance records.")

    except sqlite3.IntegrityError:
        print("Employee ID not found.")


def view_leave_records():
    with connect() as conn:
        df = pd.read_sql_query("""
            SELECT
                l.leave_id,
                e.employee_name,
                d.department_name,
                l.start_date,
                l.end_date,
                l.leave_type,
                l.approval_status
            FROM leave_records l
            JOIN employees e
                ON l.employee_id = e.employee_id
            JOIN departments d
                ON e.department_id = d.department_id
            ORDER BY l.start_date
        """, conn)

    if df.empty:
        print("No leave records found.")
    else:
        print("\nLEAVE MANAGEMENT REPORT")
        print(df.to_string(index=False))
        df.to_csv("leave_report.csv", index=False)
        print("Leave report exported: leave_report.csv")



def get_attendance_data(start_date=None, end_date=None):
    query = """
        SELECT e.employee_id, e.employee_name, d.department_name,
               a.attendance_date, a.status
        FROM attendance a
        JOIN employees e ON a.employee_id = e.employee_id
        JOIN departments d ON e.department_id = d.department_id
        WHERE 1 = 1
    """
    params = []
    if start_date:
        query += " AND a.attendance_date >= ?"
        params.append(start_date)
    if end_date:
        query += " AND a.attendance_date <= ?"
        params.append(end_date)
    query += " ORDER BY a.attendance_date, e.employee_id"
    with connect() as conn:
        return pd.read_sql_query(query, conn, params=params)


def monthly_employee_report():
    month = input("Enter month (YYYY-MM): ").strip()
    try:
        datetime.strptime(month, "%Y-%m")
    except ValueError:
        print("Use YYYY-MM format, for example 2026-12.")
        return
    df = get_attendance_data(month + "-01", month + "-31")
    if df.empty:
        print("No attendance records found for this month.")
        return

    summary = df.pivot_table(
        index=["employee_id", "employee_name", "department_name"],
        columns="status", values="attendance_date",
        aggfunc="count", fill_value=0
    ).reset_index()

    for status in ["Present", "Absent", "Leave"]:
        if status not in summary.columns:
            summary[status] = 0

    # Leave is excluded from the attendance-percentage denominator.
    denominator = summary["Present"] + summary["Absent"]
    summary["Attendance_Percentage"] = np.divide(
        summary["Present"].to_numpy(dtype=float) * 100,
        denominator.to_numpy(dtype=float),
        out=np.zeros(len(summary), dtype=float),
        where=denominator.to_numpy(dtype=float) != 0
    ).round(2)

    summary = summary[[
        "employee_id", "employee_name", "department_name",
        "Present", "Absent", "Leave", "Attendance_Percentage"
    ]]
    print("\nMONTHLY EMPLOYEE ATTENDANCE")
    print(summary.to_string(index=False))
    output = f"monthly_attendance_{month}.csv"
    summary.to_csv(output, index=False)
    print(f"Report exported: {output}")


def department_report():
    df = get_attendance_data()
    if df.empty:
        print("No attendance records available.")
        return
    counts = df.groupby(["department_name", "status"]).size().unstack(fill_value=0)
    for status in ["Present", "Absent", "Leave"]:
        if status not in counts.columns:
            counts[status] = 0
    denominator = counts["Present"] + counts["Absent"]
    counts["Attendance_Percentage"] = np.divide(
        counts["Present"].to_numpy(dtype=float) * 100,
        denominator.to_numpy(dtype=float),
        out=np.zeros(len(counts), dtype=float),
        where=denominator.to_numpy(dtype=float) != 0
    ).round(2)
    print("\nDEPARTMENT-WISE ATTENDANCE")
    print(counts.reset_index().to_string(index=False))


def export_attendance():
    df = get_attendance_data()
    if df.empty:
        print("No attendance records available to export.")
        return
    filename = "attendance_register.csv"
    df.to_csv(filename, index=False)
    print(f"Attendance register exported: {filename}")


def show_chart():
    df = get_attendance_data()
    if df.empty:
        print("No attendance records available.")
        return
    counts = df[df["status"] == "Present"].groupby("department_name").size()
    if counts.empty:
        print("No Present records available for chart.")
        return
    counts.plot(kind="bar", title="Present Records by Department",
                xlabel="Department", ylabel="Number of Present Records")
    plt.tight_layout()
    filename = "department_attendance.png"
    plt.savefig(filename)
    plt.show()
    print(f"Chart saved: {filename}")


def main():
    setup_database()
    while True:
        print("""
====== EMPLOYEE ATTENDANCE & WORKFORCE ANALYTICS ======
1. Add department
2. View departments
3. Add employee
4. View employees
5. Mark daily attendance
6. Record leave
7. Monthly employee attendance report
8. Department-wise attendance analysis
9. Export full attendance register to CSV
10. Show department attendance chart
11. View leave management report
0. Exit
""")
        choice = input("Choose an option: ").strip()
        actions = {
            "1": add_department,
            "2": list_departments,
            "3": add_employee,
            "4": list_employees,
            "5": mark_attendance,
            "6": record_leave,
            "7": monthly_employee_report,
            "8": department_report,
            "9": export_attendance,
            "10": show_chart,
            "11": view_leave_records,
        }
        if choice == "0":
            print("Thank you for using the system.")
            break
        action = actions.get(choice)
        if action:
            action()
        else:
            print("Invalid option. Choose a number from the menu.")


if __name__ == "__main__":
    main()
