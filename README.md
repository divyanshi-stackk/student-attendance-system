# 📋 Student Attendance Management System

A Python + SQL project that lets you mark daily attendance, calculate
attendance percentage, look up history by name/date, and export reports
to CSV — exactly matching the resume description:

> Developed a Python application to mark and manage daily student
> attendance, storing records in an SQL database. Automated calculation
> of attendance percentage for each student and enabled quick lookup of
> attendance history by name or date. Exported attendance reports to
> CSV for easy sharing and record-keeping.

There are **two versions** in this project:

| File | What it is | Run with |
|---|---|---|
| `attendance_system.py` | Command-line (terminal) version | `python attendance_system.py` |
| `streamlit_app.py` | Bonus web version (same logic, browser UI) | `streamlit run streamlit_app.py` |

Both use **SQLite** (via Python's built-in `sqlite3` module) as the SQL
database — no separate database server needs to be installed.

---

## 1. How it works (so you can explain it in an interview)

**Database design — two tables:**

```
students                    attendance
---------                   -----------
id  (PK)                    id  (PK)
name (UNIQUE)                student_id (FK -> students.id)
                             date
                             status  ('Present' / 'Absent')
                             UNIQUE(student_id, date)
```

- `students` stores each student once.
- `attendance` stores one row per student per date. The
  `UNIQUE(student_id, date)` constraint stops you from accidentally
  creating two attendance rows for the same student on the same day —
  if you mark someone twice, the program **updates** the existing row
  instead of duplicating it.
- Attendance % is calculated with simple SQL aggregation:
  `present_count / total_count * 100`.
- CSV export uses Python's built-in `csv` module to dump a SQL query's
  results into a `.csv` file with a timestamped filename.

**Why SQLite for a resume project:** it needs zero setup (it's just a
file on disk), it's real SQL (you can show `CREATE TABLE`, `JOIN`,
`WHERE`, `GROUP BY` in your code/interview), and it's the same skill
that transfers directly to MySQL/PostgreSQL later.

---

## 2. Running it locally (CLI version)

**Requirements:** Python 3.8+ (nothing else — no pip installs needed).

```bash
# 1. Download/clone the project folder, then move into it
cd attendance_project

# 2. Run it
python attendance_system.py
```

You'll see a menu:
```
1. Add Student
2. Mark Attendance
3. View Attendance by Date
4. View Student History & Percentage
5. View Attendance % for All Students
6. Export Attendance Report to CSV
7. Exit
```
Just type the number and follow the prompts. A file called
`attendance.db` will be created automatically in the same folder —
that's your database. You can inspect it anytime with a free tool
like **DB Browser for SQLite** (https://sqlitebrowser.org) if you
want to *see* the tables visually.

---

## 3. Running the bonus web version locally

```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

This opens a browser tab with the same features, but as clickable
forms/dropdowns instead of typing into a terminal. Great for demos.

---

## 4. Putting it on GitHub (do this first, always)

Recruiters and interviewers usually want a GitHub link, not just a
resume bullet.

```bash
cd attendance_project
git init
git add .
git commit -m "Initial commit: Student Attendance Management System"
```

Then on github.com:
1. Click **New repository** → name it e.g. `student-attendance-system`.
2. Don't initialize with a README (you already have one).
3. Copy the commands GitHub shows you under "…or push an existing
   repository from the command line", something like:
```bash
git remote add origin https://github.com/<your-username>/student-attendance-system.git
git branch -M main
git push -u origin main
```
4. Add the repo link to your resume next to the project title.

---

## 5. "Deploying" the project — what that actually means here

This is a common point of confusion for beginners: **a plain
command-line Python script isn't something you "deploy" to a URL** —
there's no website involved. What recruiters usually want to see is
either:
- **(a)** clean, working code on GitHub, or
- **(b)** an actual clickable live demo.

You get **(a)** for free from Step 4. For **(b)**, use the bonus
Streamlit web version — it's a real website you can deploy for free
in about 5 minutes:

### Deploy the web version (free, ~5 minutes)

1. Make sure `streamlit_app.py` and `requirements.txt` are pushed to
   your GitHub repo (from Step 4).
2. Go to **https://share.streamlit.io** and sign in with GitHub.
3. Click **"New app"**, pick your repo, branch (`main`), and set the
   main file path to `streamlit_app.py`.
4. Click **Deploy**. Streamlit Cloud installs `requirements.txt` and
   gives you a public URL like:
   `https://your-app-name.streamlit.app`
5. Put **that URL** on your resume/LinkedIn next to the project —
   this is what actually impresses people, since they can click it
   and use your project instantly.

**Note on the database in this free hosting:** Streamlit Cloud's
storage resets when the app restarts/sleeps, so data isn't permanent
there. That's completely fine for a portfolio demo (the point is to
show it *working*), but mention in your repo README that for
production use you'd switch to a persistent database like
PostgreSQL (e.g. via Supabase or Railway, both have free tiers).

### Alternative: turn it into a downloadable desktop app (.exe)

If you'd rather hand someone a Windows app instead of a website:
```bash
pip install pyinstaller
pyinstaller --onefile attendance_system.py
```
This creates `dist/attendance_system.exe` — a standalone Windows
executable that runs without Python installed. Good for a "Downloads"
section in your portfolio, though a live web link is generally more
convincing to recruiters since it requires zero effort from them.

---

## 6. Possible interview questions & how to answer them

- **"Why SQLite and not MySQL?"** → Zero setup, file-based, perfect
  for a single-user desktop tool; same SQL skills transfer to
  MySQL/PostgreSQL for multi-user/production systems.
- **"How did you avoid duplicate attendance records?"** → A
  `UNIQUE(student_id, date)` constraint at the database level, plus
  an `INSERT ... ON CONFLICT` (web version) / try-insert-then-update
  pattern (CLI version) so re-marking a date updates instead of
  duplicating.
- **"How is the percentage calculated?"** → SQL `COUNT` of rows where
  `status = 'Present'` divided by total `COUNT` of attendance rows for
  that student, ×100.
- **"How would you scale this?"** → Swap SQLite for PostgreSQL/MySQL,
  add user authentication (teacher login), add a `subjects`/`classes`
  table for multi-class support, and move percentage calculation into
  a SQL view for performance.

---

## 7. Possible next features (mention these as "future work" on resume/interview)

- Login system for teachers (so attendance can't be edited by anyone)
- Multiple classes/subjects, not just one student list
- Email/WhatsApp alert when a student's attendance drops below 75%
- Charts (e.g. matplotlib or the web version's built-in charts) showing
  attendance trends over the month

---

## File Summary

```
attendance_project/
├── attendance_system.py   # Main CLI application (core deliverable)
├── streamlit_app.py       # Bonus web version for live demo/deployment
├── requirements.txt       # Dependencies (only needed for web version)
└── README.md              # This file
```
