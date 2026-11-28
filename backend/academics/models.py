from django.core.exceptions import ValidationError
from django.db import models
from admissions.models import Applicant, Program
from hr.models import Employee


class Student(models.Model):
    STATUS_CHOICES = [
        ('ACTIVE', 'Active'),
        ('SUSPENDED', 'Suspended'),
        ('GRADUATED', 'Graduated'),
    ]

    applicant = models.OneToOneField(Applicant, on_delete=models.PROTECT, related_name='student')
    program = models.ForeignKey(Program, on_delete=models.PROTECT, related_name='students')
    enroll_date = models.DateField(auto_now_add=True)
    gpa = models.DecimalField(max_digits=3, decimal_places=2, default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='ACTIVE')

    def __str__(self):
        return f"{self.id} - {self.applicant.full_name}"


class Course(models.Model):
    code = models.CharField(max_length=20, unique=True)
    title = models.CharField(max_length=200)
    credit_hours = models.PositiveSmallIntegerField(default=3)
    program = models.ForeignKey(Program, on_delete=models.CASCADE, related_name='courses')

    def __str__(self):
        return f"{self.code} - {self.title}"


class CourseOffering(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='offerings')
    instructor = models.ForeignKey(
        Employee,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        limit_choices_to={'type': 'FACULTY'},
        related_name='offerings',
    )
    semester = models.CharField(max_length=20)
    room = models.CharField(max_length=50, blank=True)
    schedule = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return f"{self.course.code} ({self.semester})"


class Registration(models.Model):
    STATUS_CHOICES = [
        ('REGISTERED', 'Registered'),
        ('DROPPED', 'Dropped'),
    ]

    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='registrations')
    offering = models.ForeignKey(CourseOffering, on_delete=models.CASCADE, related_name='registrations')
    reg_date = models.DateField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='REGISTERED')

    class Meta:
        unique_together = ('student', 'offering')

    def clean(self):
        if not self.student_id:
            return
        has_paid = self.student.invoices.filter(status='PAID').exists()
        if not has_paid:
            raise ValidationError('Student must have a paid invoice before registering for courses.')

    def __str__(self):
        return f"{self.student} -> {self.offering}"


class Grade(models.Model):
    registration = models.OneToOneField(Registration, on_delete=models.CASCADE, related_name='grade')
    mark = models.DecimalField(max_digits=5, decimal_places=2)
    letter_grade = models.CharField(max_length=2, blank=True)

    def __str__(self):
        return f"{self.registration}: {self.mark}"