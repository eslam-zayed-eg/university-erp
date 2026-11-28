# University ERP System

A mini Enterprise Resource Planning (ERP) system for a university, built with **Django** and **Microsoft SQL Server**.
It integrates four functional areas around one shared database, so data entered in one module automatically drives the others.

> نظام ERP مصغّر لجامعة: أربع وحدات (Admissions, Academics, Finance, HR) مربوطة بداتابيز واحدة، وأي عملية في وحدة بتأثر تلقائيًا على الوحدات التانية.

---

## 1. Functional Areas

Selected from the ERP functional areas table (Concepts in Enterprise Resource Planning):

| # | Functional Area | Business processes covered | Django app |
|---|---|---|---|
| 1 | **Admissions** | Receive applications, evaluate applicants, accept/reject, create student records | `admissions` |
| 2 | **Academic / Student Management** | Courses, offerings, course registration, grades, GPA | `academics` |
| 3 | **Finance & Accounting** | Tuition invoices, payments, salaries | `finance` |
| 4 | **Human Resources** | Employees, faculty, attendance, leaves | `hr` |

### Business process flow

| Input | Functional Area | Process | Output |
|---|---|---|---|
| Application to join university | Admissions | Application evaluation | Student accepted, student record created |
| Course registration request | Academics | Course registration | Student registered, grade record available |
| Tuition payment | Finance & Accounting | Tuition collection | Payment recorded, invoice status updated |
| Faculty assignment / hiring | Human Resources | Employee and faculty management | Instructor assigned to course offering |

---

## 2. Technology Stack

| Layer | Technology |
|---|---|
| Language | Python 3.13 |
| Framework | Django 6.1 |
| Database | Microsoft SQL Server (SQL Server Express) |
| DB driver | `mssql-django`, `pyodbc`, ODBC Driver 18 for SQL Server |
| Charts | Chart.js (loaded from CDN) |
| Auth | Django Groups and Permissions |

---

## 3. Database Design (ERD)

```mermaid
erDiagram
    PROGRAM ||--o{ APPLICATION : "applied to"
    APPLICANT ||--o{ APPLICATION : submits
    APPLICANT ||--o| STUDENT : "becomes"
    PROGRAM ||--o{ STUDENT : enrolls
    PROGRAM ||--o{ COURSE : offers
    COURSE ||--o{ COURSE_OFFERING : "offered as"
    EMPLOYEE ||--o{ COURSE_OFFERING : teaches
    STUDENT ||--o{ REGISTRATION : makes
    COURSE_OFFERING ||--o{ REGISTRATION : has
    REGISTRATION ||--o| GRADE : receives
    STUDENT ||--o{ INVOICE : "is billed"
    INVOICE ||--o{ PAYMENT : "paid by"
    DEPARTMENT ||--o{ EMPLOYEE : contains
    EMPLOYEE ||--o{ SALARY : earns
    EMPLOYEE ||--o{ ATTENDANCE : records
    EMPLOYEE ||--o{ LEAVE : requests

    PROGRAM { int id PK
        string name
        string department
        decimal tuition_fee
        int capacity }
    APPLICANT { int id PK
        string full_name
        string national_id UK
        date birth_date
        decimal high_school_score
        string status }
    APPLICATION { int id PK
        int applicant_id FK
        int program_id FK
        date apply_date
        string decision }
    STUDENT { int id PK
        int applicant_id FK
        int program_id FK
        decimal gpa
        string status }
    COURSE { int id PK
        string code UK
        string title
        int credit_hours
        int program_id FK }
    COURSE_OFFERING { int id PK
        int course_id FK
        int instructor_id FK
        string semester
        string room }
    REGISTRATION { int id PK
        int student_id FK
        int offering_id FK
        string status }
    GRADE { int id PK
        int registration_id FK
        decimal mark
        string letter_grade }
    INVOICE { int id PK
        int student_id FK
        string semester
        decimal amount
        string status }
    PAYMENT { int id PK
        int invoice_id FK
        decimal amount
        date pay_date
        string method }
    DEPARTMENT { int id PK
        string name }
    EMPLOYEE { int id PK
        string full_name
        string national_id UK
        int department_id FK
        string type
        decimal base_salary }
    SALARY { int id PK
        int employee_id FK
        string month
        decimal base_salary
        decimal deductions
        decimal net_salary }
    ATTENDANCE { int id PK
        int employee_id FK
        date date
        time check_in
        time check_out }
    LEAVE { int id PK
        int employee_id FK
        string type
        date start_date
        date end_date
        string status }
```

Total: **15 tables** (plus Django's built-in auth/session tables).

---

## 4. Module Details

### Admissions (`admissions`)
- `Program`: degree programs with tuition fee and capacity.
- `Applicant`: personal data and high-school score.
- `Application`: links an applicant to a program, with a decision (Pending / Accepted / Rejected).

### Academics (`academics`)
- `Student`: created from an accepted applicant.
- `Course` and `CourseOffering`: courses per program, offered per semester with an instructor (from HR), room and schedule.
- `Registration`: student enrollment in an offering (unique per student and offering).
- `Grade`: mark and letter grade per registration.

### Finance (`finance`)
- `Invoice`: tuition invoice per student and semester (Unpaid / Partially Paid / Paid).
- `Payment`: payments against an invoice (cash, card, bank transfer).
- `Salary`: monthly salary; `net_salary = base_salary - deductions` is calculated automatically.

### Human Resources (`hr`)
- `Department`, `Employee` (Faculty or Staff), `Attendance`, `Leave`.

---

## 5. Cross-Module Integration (what makes it an ERP)

| # | Rule | Modules involved | Implementation |
|---|---|---|---|
| 1 | When an Application is set to **Accepted**, a **Student** and a tuition **Invoice** are created automatically | Admissions → Academics → Finance | Django signal in `admissions/signals.py` |
| 2 | When a **Payment** is saved or deleted, the **Invoice** status is recalculated (Unpaid / Partial / Paid) | Finance | Signals in `finance/models.py` |
| 3 | A student cannot **register for courses** unless they have a **paid invoice** | Finance → Academics | `Registration.clean()` validation |
| 4 | A course offering's **instructor** must be a **Faculty** employee | HR → Academics | `limit_choices_to` on the foreign key |
| 5 | **Net salary** is calculated automatically | Finance ← HR | `Salary.save()` |

---

## 6. Roles and Permissions

Roles are Django Groups, created by `python manage.py setup_roles`.

| Role | Full access | Read-only |
|---|---|---|
| **Admin** (superuser) | Everything | n/a |
| **Registrar** | Admissions, Academics | Invoices |
| **Finance Officer** | Finance (invoices, payments, salaries) | Students, Employees |
| **HR Officer** | HR (employees, attendance, leaves) | n/a |

The dashboard (cards, charts, tables, sidebar links) is filtered by the logged-in user's permissions.

Demo accounts (**for testing only, change before any real use**):

| Username | Role | Password |
|---|---|---|
| `eslam` | Admin | the password set with `createsuperuser` |
| `registrar1` | Registrar | `Test@12345` |
| `finance1` | Finance Officer | `Test@12345` |
| `hr1` | HR Officer | `Test@12345` |

---

## 7. Project Structure

```
ERP project/
├── venv/
└── backend/
    ├── manage.py
    ├── config/              settings.py, urls.py, views.py (dashboard)
    ├── templates/           dashboard.html, login.html
    ├── admissions/          models, admin, signals
    ├── academics/           models, admin
    ├── finance/             models (with signals), admin
    └── hr/
        ├── models.py, admin.py
        └── management/commands/
            ├── setup_roles.py     creates role groups and permissions
            └── seed_data.py       fills the database with demo data
```

---

## 8. Installation and Running

**Requirements:** Python 3.11+, SQL Server (Express is enough), SSMS, ODBC Driver 18 for SQL Server.

```powershell
# 1) Create the database in SSMS
#    CREATE DATABASE UniversityERP;

# 2) Create and activate a virtual environment
python -m venv venv
venv\Scripts\activate

# 3) Install dependencies
pip install django mssql-django pyodbc

# 4) Configure the database host in backend/config/settings.py
#    'HOST': r'YOUR-PC-NAME\SQLEXPRESS'

# 5) Create tables
cd backend
python manage.py migrate

# 6) Create roles, an admin user, and demo data
python manage.py setup_roles
python manage.py createsuperuser
python manage.py seed_data

# 7) Run
python manage.py runserver
```

Then open:

| URL | Purpose |
|---|---|
| `http://127.0.0.1:8000/login/` | Sign in |
| `http://127.0.0.1:8000/` | Dashboard |
| `http://127.0.0.1:8000/admin/` | Admin panel (data entry) |

---

## 9. Demo Scenario (step by step)

**Part A: The full business cycle (as Admin)**

1. Sign in as `eslam`. Show the **Dashboard**: KPI cards and four charts.
2. Go to **Applicants → Add**: create a new applicant (14-digit national ID).
3. Go to **Applications → Add**: link the applicant to *Computer Science*, decision **Pending**.
4. Change the decision to **Accepted** and save.
5. Show **Students**: a student was created automatically.
6. Show **Invoices**: a tuition invoice (20,000, status **Unpaid**) was created automatically.
7. Go to **Registrations → Add** for this student: the system **rejects it** (unpaid invoice).
8. Open the invoice and add a **Payment** of 20,000: the status becomes **Paid**.
9. Retry the **Registration**: it is now **accepted**.
10. Add a **Grade** for that registration.
11. Open the Dashboard again: Revenue and the charts have been updated.

**Part B: Roles and permissions**

12. Sign in as `hr1`: only HR data and the Employees card are visible.
13. Sign in as `finance1`: Finance pages plus Revenue, Payroll and Collection Rate; Students and Employees are read-only.
14. Sign in as `registrar1`: Admissions and Academics only; no Revenue or Payroll, no HR.

**Part C: HR and payroll**

15. As Admin, add a **Salary** for an employee: base 15,000, deductions 500; the net (14,500) is calculated automatically.
16. Show **Attendance** and **Leaves** for the employees.

---

## 10. Possible Future Work

- Additional modules: Library Management, Procurement, Assets, Inventory (from the functional areas table).
- REST API (Django REST Framework) for mobile or web front-ends.
- Registration checks per semester (paid invoice for that semester only).
- Reports export (PDF / Excel) and email notifications.
