# SSC 10th Board Exam Practice Test & Student Performance Dashboard
### महाराष्ट्र राज्य मंडळ इयत्ता १० वी (SSC) सराव चाचणी व विद्यार्थी प्रगती डॅशबोर्ड

A modern, bilingual (**Marathi default** + **English**), full-stack Django web application for Maharashtra State Board SSC Class 10 schools to record marks across 6+ practice tests for all 9 subjects, analyze student & class performance with Chart.js, import/export Excel & CSV files, and download Marathi/English PDF report cards.

---

## Features

- **Bilingual Interface (`English | मराठी`)**: Defaults to natural, simple Marathi suitable for Marathi-medium students and teachers. Instant switcher in the navbar saves preferences across session, cookie, and user profile.
- **Role-Based Authentication**:
  - **Student Login**: Roll Number + Password (strictly restricted to their own dashboard & report).
  - **Teacher / Admin Login**: Username + Password (full class management, marks entry, verification lock, analytics & reports).
- **Student Management**: Add, edit, delete (with confirmation modal), search, filter by roll number / name / division, sort by roll number, and prevent duplicate roll numbers within the same class & academic year.
- **9 Configurable SSC Subjects**: Marathi, Hindi, English, Mathematics 1, Mathematics 2, Science 1, Science 2, History, and Geography — with configurable per-test maximum & passing marks.
- **6+ Practice Tests**: Pre-configured Tests 1–6 plus ability to add an optional 7th (or more) practice test.
- **Strict Marks Validation & Status Distinction**:
  - Rejects negative marks and marks exceeding the subject's configured maximum.
  - Missing/blank marks are stored as **Pending (`प्रलंबित`)** and are **never** treated as zero.
  - Clearly distinguishes **Evaluated (`मूल्यमापित`)**, **Absent (`अनुपस्थित`)**, **In Progress (`अपूर्ण`)**, and **Pending (`प्रलंबित`)**.
- **Lock, Reopen & Audit Trail**: Teachers can lock tests after verification, reopen for corrections, and review a full `MarksAuditLog` history.
- **Student & Teacher Analytics Dashboards**: Interactive Chart.js visualizations, supportive non-discouraging academic insights, school-level division comparison, and teacher remarks.
- **PDF & Excel/CSV Reports**:
  - Server-side downloadable PDF reports with crisp **inline vector SVG charts** and **accurate Devanagari (Marathi) text shaping** via headless Microsoft Edge/Chrome (with built-in Print-to-PDF preview fallback).
  - `.xlsx` and `.csv` import/export (built-in pure-Python OOXML support works out of the box even without `openpyxl`; uses `openpyxl` automatically if installed).
- **Modern Responsive UI**: Blue & white education theme, clean collapsible sidebar, Devanagari Unicode typography (`Noto Sans Devanagari` / `Nirmala UI`), and optional Dark Mode.
- **PostgreSQL Ready**: Uses SQLite for local development and supports PostgreSQL via `.env` variables.

---

## Quick Start on Windows

1. **Open PowerShell inside the project folder:**
   ```powershell
   cd "c:\Users\tenga\OneDrive\Desktop\Student dashboard"
   ```

2. **(Optional) Create & activate a virtual environment:**
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```
   *(If Django is already installed globally on your machine, you can skip creating `.venv`.)*

3. **Run database migrations:**
   ```powershell
   python manage.py makemigrations dashboard
   python manage.py migrate
   ```

4. **Load sample Maharashtra SSC data (15 students, 9 subjects, 6 tests):**
   ```powershell
   python manage.py seed_data
   ```

5. **Start the development server:**
   ```powershell
   python manage.py runserver
   ```

6. **Open in your browser:**
   Visit [http://127.0.0.1:8000/](http://127.0.0.1:8000/)

---

## Sample Login Credentials (from `seed_data`)

| Role | Login Field | Value | Password |
|---|---|---|---|
| **Admin / Teacher** | Username | `admin` | `admin123` |
| **Teacher** | Username | `teacher1` | `teacher123` |
| **Student** | Roll Number | `1` to `15` | `student123` |

---

## Switching to PostgreSQL (Production)

1. Install driver: `pip install "psycopg[binary]>=3.1.18"`
2. Copy `.env.example` to `.env` and update:
   ```env
   DJANGO_DEBUG=False
   DJANGO_SECRET_KEY=your-strong-random-secret
   DJANGO_ALLOWED_HOSTS=yourdomain.com,localhost
   DB_ENGINE=postgresql
   DB_NAME=ssc_dashboard
   DB_USER=postgres
   DB_PASSWORD=your_password
   DB_HOST=127.0.0.1
   DB_PORT=5432
   ```
   *(Or set `DATABASE_URL=postgresql://user:password@host:5432/ssc_dashboard`.)*
3. Run `python manage.py migrate` and `python manage.py seed_data`.

---

## Running Automated Tests

```powershell
python manage.py test dashboard
```

---

## Project Structure

```
Student dashboard/
├── config/                    # Django project settings, URLs, WSGI/ASGI
├── dashboard/
│   ├── models.py              # School, AcademicYear, Student, Teacher, Subject,
│   │                          # PracticeTest, TestSubjectConfig, StudentTestResult,
│   │                          # SubjectMarks, TeacherRemarks, MarksAuditLog
│   ├── translations.py        # Complete English & Marathi dictionary + context processor
│   ├── analytics.py           # Student, class & school analytics engine
│   ├── spreadsheet.py         # CSV & XLSX import/export (openpyxl or pure-Python fallback)
│   ├── pdf_export.py          # Headless Edge/Chrome PDF export + inline SVG charts
│   ├── forms.py               # Validated bilingual forms
│   ├── views/                 # Modular auth, student, and teacher views
│   ├── templatetags/          # Localized filters & formatting tags
│   ├── management/commands/   # seed_data command
│   └── tests.py               # Comprehensive automated test suite
├── templates/                 # Responsive Bootstrap 5 templates & print/PDF reports
├── static/                    # Custom CSS theme (Light/Dark + Devanagari) & Chart.js logic
├── requirements.txt
└── .env.example
```
