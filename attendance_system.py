"""
Student Attendance Management System
--------------------------------------
A beginner-friendly Python + SQL project.
"""

import sqlite3
import csv
import os
from datetime import datetime

DB_NAME = "attendance.db"


def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def initialize_database():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            date TEXT NOT NULL,
            status TEXT NOT NULL CHECK(status IN ('Present', 'Absent')),
            FOREIGN KEY (student_id) REFERENCES students(id),
            UNIQUE(student_id, date)
        )
    """)

    conn.commit()
    conn.close()


def add_student():
    name = input("Enter student name: ").strip()
    if not name:
        print("Name cannot be empty.\n")
        return

    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO students (name) VALUES (?)", (name,))
        conn.commit()
        print("Student " + name + " added successfully.\n")
    except sqlite3.IntegrityError:
        print("Student " + name + " already exists.\n")
    finally:
        conn.close()


def list_students():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name FROM students ORDER BY name")
    rows = cursor.fetchall()
    conn.close()
    return rows


def mark_attendance():
    students = list_students()
    if not students:
        print("No students found. Please add students first.\n")
        return

    date_str = input("Enter date (YYYY-MM-DD) or press Enter for today: ").strip()
    if not date_str:
        date_str = datetime.now().strftime("%Y-%m-%d")

    try:
        datetime.strptime(date_str, "%Y-%m-%d")
    except ValueError:
        print("Invalid date format. Use YYYY-MM-DD.\n")
        return

    conn = get_connection()
    cursor = conn.cursor()

    print("\nMarking attendance for " + date_str)
    print("Enter P for Present, A for Absent\n")

    for student_id, name in students:
        while True:
            status_input = input("  " + name + ": ").strip().upper()
            if status_input in ("P", "A"):
                status = "Present" if status_input == "P" else "Absent"
                break
            print("   Please enter only P or A.")

        try:
            cursor.execute(
                "INSERT INTO attendance (student_id, date, status) VALUES (?, ?, ?)",
                (student_id, date_str, status),
            )
        except sqlite3.IntegrityError:
            cursor.execute(
                "UPDATE attendance SET status = ? WHERE student_id = ? AND date = ?",
                (status, student_id, date_str),
            )

    conn.commit()
    conn.close()
    print("\nAttendance for " + date_str + " saved successfully.\n")


def view_attendance_by_date():
    date_str = input("Enter date (YYYY-MM-DD): ").strip()
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT s.name, a.status
        FROM attendance a
        JOIN students s ON s.id = a.student_id
        WHERE a.date = ?
        ORDER BY s.name
    """, (date_str,))
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        print("No attendance records found for " + date_str + ".\n")
        return

    print("\nAttendance for " + date_str)
    print("-" * 30)
    for name, status in rows:
        print("  " + name.ljust(20) + status)
    print()


def view_student_history():
    name = input("Enter student name: ").strip()
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT id FROM students WHERE name = ?", (name,))
    result = cursor.fetchone()
    if not result:
        print("No student named " + name + " found.\n")
        conn.close()
        return

    student_id = result[0]
    cursor.execute("""
        SELECT date, status FROM attendance
        WHERE student_id = ?
        ORDER BY date
    """, (student_id,))
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        print("No attendance records yet for " + name + ".\n")
        return

    total = len(rows)
    present = sum(1 for _, status in rows if status == "Present")
    percentage = (present / total) * 100

    print("\nAttendance history for " + name)
    print("-" * 30)
    for date_str, status in rows:
        print("  " + date_str + "   " + status)
    print("-" * 30)
    print("  Total classes : " + str(total))
    print("  Present       : " + str(present))
    print("  Percentage    : " + format(percentage, ".2f") + "%\n")


def calculate_all_percentages():
    students = list_students()
    if not students:
        print("No students found.\n")
        return

    conn = get_connection()
    cursor = conn.cursor()

    print("\nAttendance Percentage Report")
    print("-" * 40)
    print("  " + "Name".ljust(20) + "Present".ljust(10) + "Total".ljust(8) + "%")

    for student_id, name in students:
        cursor.execute("SELECT COUNT(*) FROM attendance WHERE student_id = ?", (student_id,))
        total = cursor.fetchone()[0]

        cursor.execute(
            "SELECT COUNT(*) FROM attendance WHERE student_id = ? AND status = 'Present'",
            (student_id,),
        )
        present = cursor.fetchone()[0]

        percentage = (present / total * 100) if total > 0 else 0.0
        print("  " + name.ljust(20) + str(present).ljust(10) + str(total).ljust(8) + format(percentage, ".2f"))

    conn.close()
    print()


def export_to_csv():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT s.name, a.date, a.status
        FROM attendance a
        JOIN students s ON s.id = a.student_id
        ORDER BY a.date, s.name
    """)
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        print("No attendance data to export yet.\n")
        return

    filename = "attendance_report_" + datetime.now().strftime("%Y%m%d_%H%M%S") + ".csv"
    with open(filename, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Student Name", "Date", "Status"])
        writer.writerows(rows)

    full_path = os.path.abspath(filename)
    print("Report exported successfully -> " + full_path + "\n")


def main_menu():
    initialize_database()

    menu = """
==========================================
   STUDENT ATTENDANCE MANAGEMENT SYSTEM
==========================================
1. Add Student
2. Mark Attendance
3. View Attendance by Date
4. View Student History and Percentage
5. View Attendance Percent for All Students
6. Export Attendance Report to CSV
7. Exit
==========================================
"""
    while True:
        print(menu)
        choice = input("Enter your choice (1-7): ").strip()

        if choice == "1":
            add_student()
        elif choice == "2":
            mark_attendance()
        elif choice == "3":
            view_attendance_by_date()
        elif choice == "4":
            view_student_history()
        elif choice == "5":
            calculate_all_percentages()
        elif choice == "6":
            export_to_csv()
        elif choice == "7":
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Please enter a number between 1 and 7.\n")


if __name__ == "__main__":
    main_menu()