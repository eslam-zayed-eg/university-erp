import random
from datetime import date, time, timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from academics.models import Course, CourseOffering, Grade, Registration, Student
from admissions.models import Applicant, Application, Program
from finance.models import Invoice, Payment, Salary
from hr.models import Attendance, Department, Employee, Leave

FIRST = ['Ahmed', 'Mohamed', 'Mahmoud', 'Omar', 'Youssef', 'Khaled', 'Ali', 'Hassan', 'Karim', 'Mostafa',
         'Sara', 'Nour', 'Mona', 'Heba', 'Fatma', 'Aya', 'Mariam', 'Salma', 'Laila', 'Dina']
LAST = ['Hassan', 'Ibrahim', 'Mansour', 'Saleh', 'Farouk', 'Nasser', 'Salem', 'Fawzy', 'Gamal', 'Said',
        'Abdelrahman', 'Khalil', 'Morsy', 'Zaki', 'Hegazy']

PROGRAMS = [
    ('Computer Science', 'Faculty of Computing', 20000),
    ('Information Systems', 'Faculty of Computing', 18000),
    ('Business Administration', 'Faculty of Business', 15000),
    ('Mechanical Engineering', 'Faculty of Engineering', 25000),
    ('Pharmacy', 'Faculty of Pharmacy', 30000),
]

COURSES = {
    'Computer Science': [('CS101', 'Intro to Programming'), ('CS201', 'Data Structures'),
                         ('CS301', 'Databases'), ('CS401', 'Operating Systems')],
    'Information Systems': [('IS101', 'Intro to IS'), ('IS201', 'Systems Analysis'),
                            ('IS301', 'ERP Systems'), ('IS401', 'Business Intelligence')],
    'Business Administration': [('BA101', 'Principles of Management'), ('BA201', 'Marketing'),
                                ('BA301', 'Accounting'), ('BA401', 'Strategic Management')],
    'Mechanical Engineering': [('ME101', 'Engineering Drawing'), ('ME201', 'Thermodynamics'),
                               ('ME301', 'Fluid Mechanics'), ('ME401', 'Machine Design')],
    'Pharmacy': [('PH101', 'Pharmaceutical Chemistry'), ('PH201', 'Pharmacology'),
                 ('PH301', 'Pharmaceutics'), ('PH401', 'Clinical Pharmacy')],
}

DEPARTMENTS = ['Computer Science Dept', 'Business Dept', 'Engineering Dept', 'Pharmacy Dept',
               'Administration', 'Finance Office', 'IT Support']


def letter(mark):
    if mark >= 90: return 'A'
    if mark >= 80: return 'B'
    if mark >= 70: return 'C'
    if mark >= 60: return 'D'
    return 'F'


def name():
    return f'{random.choice(FIRST)} {random.choice(LAST)}'


def month_str(d):
    return f'{d.year}-{d.month:02d}'


class Command(BaseCommand):
    help = 'Fill the database with realistic demo data'

    @transaction.atomic
    def handle(self, *args, **options):
        random.seed(42)
        today = timezone.now().date()

        # ---------- Programs, departments, employees ----------
        programs = {}
        for pname, dept, fee in PROGRAMS:
            programs[pname], _ = Program.objects.get_or_create(
                name=pname, defaults={'department': dept, 'tuition_fee': fee, 'capacity': 150})

        departments = [Department.objects.get_or_create(name=n)[0] for n in DEPARTMENTS]

        faculty, staff = [], []
        for i in range(1, 15):
            is_faculty = i <= 8
            nid = f'28{i:012d}'
            emp, _ = Employee.objects.get_or_create(
                national_id=nid,
                defaults={
                    'full_name': ('Dr. ' if is_faculty else '') + name(),
                    'department': departments[(i - 1) % 4] if is_faculty else departments[4 + i % 3],
                    'job_title': random.choice(['Professor', 'Associate Professor', 'Lecturer']) if is_faculty
                                 else random.choice(['Accountant', 'Registrar Clerk', 'HR Specialist', 'IT Technician']),
                    'hire_date': today - timedelta(days=random.randint(200, 3000)),
                    'type': 'FACULTY' if is_faculty else 'STAFF',
                    'base_salary': random.choice([14000, 16000, 18000, 20000]) if is_faculty
                                   else random.choice([6000, 7500, 9000, 10000]),
                })
            (faculty if emp.type == 'FACULTY' else staff).append(emp)
        all_faculty = list(Employee.objects.filter(type='FACULTY'))

        # ---------- Courses and offerings ----------
        offerings_by_program = {}
        for pname, items in COURSES.items():
            offerings_by_program[pname] = []
            for code, title in items:
                course, _ = Course.objects.get_or_create(
                    code=code, defaults={'title': title, 'credit_hours': 3, 'program': programs[pname]})
                off = CourseOffering.objects.filter(course=course, semester='Fall 2026').order_by('id').first()
                if off is None:
                    off = CourseOffering.objects.create(
                        course=course, semester='Fall 2026',
                        instructor=random.choice(all_faculty),
                        room=f'Hall {random.randint(1, 12)}',
                        schedule=random.choice(['Sun/Tue 10:00', 'Mon/Wed 12:00', 'Sat/Thu 09:00']))
                offerings_by_program[pname].append(off)

        # ---------- Applicants, applications (signals create students + invoices) ----------
        created_apps = 0
        for i in range(1, 61):
            nid = f'30{i:012d}'
            if Applicant.objects.filter(national_id=nid).exists():
                continue
            decision = random.choices(['ACCEPTED', 'PENDING', 'REJECTED'], weights=[55, 25, 20])[0]
            applicant = Applicant.objects.create(
                full_name=name(), national_id=nid,
                birth_date=date(2006, 1, 1) + timedelta(days=random.randint(0, 700)),
                phone='01' + random.choice('0125') + str(random.randint(10000000, 99999999)),
                email=f'applicant{i}@example.com',
                high_school_score=Decimal(random.randint(600, 990)) / 10,
                status={'ACCEPTED': 'NEW', 'PENDING': 'UNDER_REVIEW', 'REJECTED': 'REJECTED'}[decision])
            Application.objects.create(
                applicant=applicant, program=random.choice(list(programs.values())), decision=decision)
            created_apps += 1

        # ---------- Payments (spread over the last 5 months) ----------
        paid_students = []
        for inv in Invoice.objects.filter(payments__isnull=True).select_related('student'):
            roll = random.random()
            if roll < 0.20:
                continue  # stays Unpaid
            amounts = [inv.amount] if roll < 0.65 else [(inv.amount * Decimal('0.5')).quantize(Decimal('1'))]
            if len(amounts) == 1 and roll < 0.45:
                half = (inv.amount / 2).quantize(Decimal('1'))
                amounts = [half, inv.amount - half]
            for amt in amounts:
                p = Payment.objects.create(invoice=inv, amount=amt, method=random.choice(['CASH', 'CARD', 'TRANSFER']))
                Payment.objects.filter(pk=p.pk).update(pay_date=today - timedelta(days=random.randint(0, 150)))
        for inv in Invoice.objects.filter(status='PAID'):
            paid_students.append(inv.student)

        # ---------- Registrations and grades (only students with a paid invoice) ----------
        for student in set(paid_students):
            offs = offerings_by_program.get(student.program.name, [])
            for off in random.sample(offs, k=min(len(offs), random.randint(2, 4))):
                reg, new = Registration.objects.get_or_create(student=student, offering=off)
                if new and random.random() < 0.8:
                    mark = Decimal(random.randint(45, 100))
                    Grade.objects.create(registration=reg, mark=mark, letter_grade=letter(mark))
            Student.objects.filter(pk=student.pk).update(gpa=Decimal(random.randint(200, 400)) / 100)

        # ---------- Attendance (last 20 weekdays), leaves, salaries ----------
        employees = list(Employee.objects.all())
        days = []
        d = today
        while len(days) < 20:
            if d.weekday() not in (4, 5):  # skip Fri/Sat
                days.append(d)
            d -= timedelta(days=1)
        for emp in employees:
            for day in days:
                if random.random() < 0.92:
                    Attendance.objects.get_or_create(
                        employee=emp, date=day,
                        defaults={'check_in': time(8, random.randint(0, 45)),
                                  'check_out': time(15, random.randint(0, 59))})
            if random.random() < 0.5:
                start = today + timedelta(days=random.randint(-30, 30))
                Leave.objects.get_or_create(
                    employee=emp, start_date=start,
                    defaults={'type': random.choice(['ANNUAL', 'SICK', 'UNPAID']),
                              'end_date': start + timedelta(days=random.randint(1, 5)),
                              'status': random.choice(['PENDING', 'APPROVED', 'REJECTED'])})

        for back in range(3):
            m = (today.replace(day=1) - timedelta(days=30 * back)).replace(day=1)
            for emp in employees:
                Salary.objects.get_or_create(
                    employee=emp, month=month_str(m),
                    defaults={'base_salary': emp.base_salary,
                              'deductions': Decimal(random.choice([0, 200, 500, 800]))})

        self.stdout.write(self.style.SUCCESS(
            f'Done. New applications: {created_apps} | Applicants: {Applicant.objects.count()} | '
            f'Students: {Student.objects.count()} | Invoices: {Invoice.objects.count()} | '
            f'Payments: {Payment.objects.count()} | Employees: {Employee.objects.count()}'))