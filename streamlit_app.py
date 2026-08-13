import sqlite3
import pandas as pd
import streamlit as st
from datetime import date
 
DB_NAME = "attendance.db"
 
 
def get_connection():
    conn = sqlite3.connect(DB_NAME, check_same_thread=False)
    return conn
 
 
def initialize_database():
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE
        )
    """)
    conn.execute("""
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
 
 
st.set_page_config(page_title="Attendance Management System", page_icon="📋")
initialize_database()
 
st.title("Student Attendance Management System")
 
menu = st.sidebar.radio(
    "Menu",
    ["Add Student", "Mark Attendance", "View by Date", "Student History", "All Percentages", "Export CSV"],
)
 
conn = get_connection()
 
if menu == "Add Student":
    st.subheader("Add a New Student")
    name = st.text_input("Student name")
    if st.button("Add Student"):
        clean_name = name.strip()
        if clean_name:
            try:
                conn.execute("INSERT INTO students (name) VALUES (?)", (clean_name,))
                conn.commit()
                st.success("Student added: " + clean_name)
            except sqlite3.IntegrityError:
                st.warning("Student already exists: " + clean_name)
        else:
            st.error("Name cannot be empty.")
 
elif menu == "Mark Attendance":
    st.subheader("Mark Daily Attendance")
    students = conn.execute("SELECT id, name FROM students ORDER BY name").fetchall()
    if not students:
        st.info("Add students first.")
    else:
        chosen_date = st.date_input("Date", value=date.today())
        status_map = {}
        for sid, name in students:
            status_map[sid] = st.selectbox(name, ["Present", "Absent"], key="status_" + str(sid))
        if st.button("Save Attendance"):
            for sid, status in status_map.items():
                conn.execute("""
                    INSERT INTO attendance (student_id, date, status) VALUES (?, ?, ?)
                    ON CONFLICT(student_id, date) DO UPDATE SET status=excluded.status
                """, (sid, str(chosen_date), status))
            conn.commit()
            st.success("Attendance saved for " + str(chosen_date))
 
elif menu == "View by Date":
    st.subheader("View Attendance by Date")
    chosen_date = st.date_input("Select date", value=date.today())
    df = pd.read_sql_query("""
        SELECT s.name AS Name, a.status AS Status
        FROM attendance a JOIN students s ON s.id = a.student_id
        WHERE a.date = ?
        ORDER BY s.name
    """, conn, params=(str(chosen_date),))
    if not df.empty:
        st.dataframe(df, use_container_width=True)
    else:
        st.info("No records for this date.")
 
elif menu == "Student History":
    st.subheader("Student Attendance History and Percentage")
    students = conn.execute("SELECT name FROM students ORDER BY name").fetchall()
    names = [s[0] for s in students]
    if names:
        chosen = st.selectbox("Select student", names)
        df = pd.read_sql_query("""
            SELECT a.date AS Date, a.status AS Status
            FROM attendance a JOIN students s ON s.id = a.student_id
            WHERE s.name = ?
            ORDER BY a.date
        """, conn, params=(chosen,))
        if not df.empty:
            st.dataframe(df, use_container_width=True)
            total = len(df)
            present = (df["Status"] == "Present").sum()
            pct = present / total * 100
            st.metric("Attendance Percent", format(pct, ".2f") + "%")
        else:
            st.info("No records yet.")
    else:
        st.info("No students found.")
 
elif menu == "All Percentages":
    st.subheader("Attendance Percentage - All Students")
    df = pd.read_sql_query("""
        SELECT s.name AS Name,
               SUM(CASE WHEN a.status='Present' THEN 1 ELSE 0 END) AS Present,
               COUNT(a.id) AS Total
        FROM students s LEFT JOIN attendance a ON s.id = a.student_id
        GROUP BY s.name
    """, conn)
    if not df.empty:
        df["Percentage"] = (df["Present"] / df["Total"].replace(0, pd.NA) * 100).round(2)
        st.dataframe(df, use_container_width=True)
    else:
        st.info("No students found.")
 
elif menu == "Export CSV":
    st.subheader("Export Attendance Report")
    df = pd.read_sql_query("""
        SELECT s.name AS Name, a.date AS Date, a.status AS Status
        FROM attendance a JOIN students s ON s.id = a.student_id
        ORDER BY a.date, s.name
    """, conn)
    if not df.empty:
        csv_data = df.to_csv(index=False).encode("utf-8")
        st.download_button("Download CSV", csv_data, "attendance_report.csv", "text/csv")
        st.dataframe(df, use_container_width=True)
    else:
        st.info("No attendance data to export yet.")
 
conn.close()