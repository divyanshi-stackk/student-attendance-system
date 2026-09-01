# 📋 Student Attendance Management System

A full-stack mini-project built with **Python and SQL** that digitizes
the everyday task of taking student attendance — replacing paper
registers and manual percentage calculations with an application that
stores records in a real database, calculates statistics automatically,
and exports shareable reports.

The project exists in two forms: a **command-line version** (the core
deliverable, showing raw Python + SQL skills) and a **deployed web
version** (built with Streamlit, so anyone can try it instantly without
installing anything).

🔗 **Live Demo:** https://student-attendance-system-uzp7mtakf9q3sqzndqqguz.streamlit.app
🔗 **GitHub Repo:** https://github.com/divyanshi-stackk/student-attendance-system

---

## 📖 Table of Contents

1. [Problem This Solves](#-problem-this-solves)
2. [Features](#-features)
3. [Tech Stack](#️-tech-stack)
4. [Project Architecture](#-project-architecture)
5. [Database Design](#️-database-design)
6. [How Each Feature Works](#-how-each-feature-works)
7. [Deployment](#-deployment)
8. [File Structure](#-file-structure)
9. [Challenges & How They Were Solved](#-challenges--how-they-were-solved)
10. [What I Learned](#-what-i-learned)
11. [Future Enhancements](#-future-enhancements)

---

## 🎯 Problem This Solves

Manually tracking attendance on paper or in spreadsheets has real
problems: it's easy to mark someone twice by mistake, calculating each
student's attendance percentage by hand is tedious and error-prone, and
searching for "how many days was Riya present in August?" means
flipping through pages or scrolling a huge sheet. This project solves
all three by moving attendance into a proper SQL database with
built-in rules (no duplicate entries per day), automatic percentage
calculations, and instant search by name or date.

---

## ✨ Features

- **Add & manage students** — each student is stored once in the database with a unique name
- **Mark daily attendance** — record Present/Absent for every student on a chosen date
- **Duplicate-proof by design** — the database itself enforces one attendance record per student per day; re-marking a date **updates** the existing record instead of creating a second one
- **Lookup by date** — instantly view who was present/absent on any given day
- **Lookup by student** — view a student's full attendance history and their running percentage
- **Class-wide report** — see every student's Present count, Total classes, and Percentage in one table
- **CSV export** — download attendance data as a `.csv` file, ready to share with faculty or import into Excel/Google Sheets
- **Two interfaces, same logic:**
  - `attendance_system.py` — terminal/CLI menu-driven app
  - `streamlit_app.py` — browser-based version with forms, dropdowns, and a downloadable file — this is what's deployed live

---

## 🛠️ Tech Stack

| Layer | Technology | Why |
|---|---|---|
| Language | Python 3 | Core application logic, beginner-friendly, huge ecosystem |
| Database | SQLite (`sqlite3`) | Zero-setup, file-based, real SQL — same skills transfer to MySQL/PostgreSQL |
| Web UI | Streamlit | Turns a Python script into a shareable web app with minimal code |
| Data handling | Pandas | Used in the web version for displaying/formatting query results as tables |
| Reports | Python `csv` module | Built-in, no extra dependency needed for exports |
| Hosting | Streamlit Community Cloud | Free tier, deploys directly from GitHub |

---

## 🏗️ Project Architecture

![System Architecture](architecture.svg)

The system is built in three clearly separated layers, which is a
core software design principle:

1. **Interface layer** — two independent front ends (a terminal menu
   and a Streamlit web UI) handle only user interaction. Neither
   contains any database logic itself.
2. **Application logic layer** — a shared set of Python functions
   (`add_student()`, `mark_attendance()`, `calculate_percentages()`,
   etc.) contains all the actual business rules. Both interfaces call
   into this same logic, so a bug fix or new rule only needs to be
   written once.
3. **Data layer** — a single SQLite database (`attendance.db`) with
   two related tables enforces data integrity itself (uniqueness,
   valid status values, foreign keys) rather than trusting the
   application code alone.

On top of this, a **deployment pipeline** connects local development
to a live, public URL: code is pushed to GitHub, and Streamlit Cloud
watches that repository, automatically installing dependencies from
`requirements.txt` and running `streamlit_app.py` to serve the live
demo — meaning every `git push` can update the public app with zero
manual server management.

---

## 🗄️ Database Design

Two tables, connected with a foreign key:

```sql
CREATE TABLE students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE attendance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL,
    date TEXT NOT NULL,
    status TEXT NOT NULL CHECK(status IN ('Present', 'Absent')),
    FOREIGN KEY (student_id) REFERENCES students(id),
    UNIQUE(student_id, date)
);
```

- **`students`** — one row per student, name must be unique.
- **`attendance`** — one row per student *per date*. The
  `UNIQUE(student_id, date)` constraint is the key design decision: it
  makes duplicate attendance entries impossible at the database level,
  not just something the application code has to remember to check.
- **`CHECK(status IN ('Present', 'Absent'))`** — guarantees no invalid
  status value (like a typo "Presnt") can ever be stored.
- **`FOREIGN KEY`** — ties every attendance row to a real student,
  preventing orphaned records.

---

## ⚙️ How Each Feature Works

**Marking attendance without duplicates:**
The app tries to `INSERT` a new attendance row. If one already exists
for that student+date (violating the `UNIQUE` constraint), it catches
that error and runs an `UPDATE` instead — so re-marking a date is safe
and idempotent.

**Calculating attendance percentage:**
```sql
present_count = COUNT(*) WHERE status = 'Present'
total_count   = COUNT(*) for that student
percentage    = (present_count / total_count) * 100
```
This is computed on demand with a SQL query rather than stored, so it's
always accurate and never goes stale.

**Lookup by name or date:**
Both use a `JOIN` between `students` and `attendance` filtered by a
`WHERE` clause (`WHERE s.name = ?` or `WHERE a.date = ?`), returning
only relevant rows instead of scanning everything in application code.

**CSV export:**
A single query joins and orders all attendance records, then Python's
`csv.writer` streams the result straight into a timestamped `.csv`
file — no manual string formatting needed.

---

## 🌐 Deployment

The web version is deployed on **Streamlit Community Cloud**, which
builds and hosts the app directly from this GitHub repository:

1. Code pushed to GitHub (this repo)
2. Streamlit Cloud connects to the repo, reads `requirements.txt`,
   installs dependencies, and runs `streamlit_app.py`
3. Every `git push` to `main` can be configured to auto-redeploy the
   live app with the latest changes

> **Note:** the free-tier hosting resets its file storage when the app
> sleeps/restarts, so data entered on the live demo isn't permanent.
> For a production version, the natural next step is swapping SQLite
> for a persistent hosted database like PostgreSQL (e.g. via Supabase
> or Railway's free tiers).

---

## 📂 File Structure

```
attendance_project/
├── attendance_system.py   # Command-line application (core deliverable)
├── streamlit_app.py       # Web application (the deployed version)
├── requirements.txt       # Python dependencies for the web version
├── architecture.svg       # System architecture diagram
└── README.md              # This file
```

---

## 🧩 Challenges & How They Were Solved

- **Preventing duplicate attendance entries** → solved at the database
  level with a `UNIQUE(student_id, date)` constraint instead of
  relying on application code to check first.
- **Keeping both interfaces in sync** → both versions use the exact
  same table schema and near-identical SQL queries, so a fix or change
  to the data logic applies the same way to both the CLI and web app.
- **Free hosting's non-persistent storage** → documented clearly as a
  known limitation rather than a bug, with a stated upgrade path
  (PostgreSQL) for anyone extending the project.

---

## 📚 What I Learned

- Designing a relational schema with proper constraints (`UNIQUE`,
  `FOREIGN KEY`, `CHECK`) instead of relying on application-level
  validation alone
- Writing SQL queries with `JOIN`, `WHERE`, `GROUP BY`, and aggregate
  functions (`COUNT`, `SUM`) to compute statistics on demand
  instead of storing derived data
- Separating core logic from the user interface, so the same backend
  powers two very different front ends (terminal vs. web), and how to
  package and deploy a Python app as an actual live website using
  Streamlit Cloud and GitHub

---

## 📈 Future Enhancements

- Teacher login/authentication so attendance can't be edited by anyone
- Support for multiple classes/subjects instead of one flat student list
- Automated low-attendance alerts (e.g. email/WhatsApp if below 75%)
- Attendance trend charts over the month/semester
- Migrate from SQLite to PostgreSQL for persistent, multi-user storage
- Bulk import students from an existing CSV/Excel roster