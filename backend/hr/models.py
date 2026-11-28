from django.db import models


class Department(models.Model):
    name = models.CharField(max_length=150, unique=True)

    def __str__(self):
        return self.name


class Employee(models.Model):
    TYPE_CHOICES = [
        ('FACULTY', 'Faculty'),
        ('STAFF', 'Staff'),
    ]

    full_name = models.CharField(max_length=200)
    national_id = models.CharField(max_length=14, unique=True)
    department = models.ForeignKey(Department, on_delete=models.PROTECT, related_name='employees')
    job_title = models.CharField(max_length=150)
    hire_date = models.DateField()
    type = models.CharField(max_length=10, choices=TYPE_CHOICES, default='STAFF')
    base_salary = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    def __str__(self):
        return f"{self.full_name} ({self.job_title})"


class Attendance(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='attendance')
    date = models.DateField()
    check_in = models.TimeField(null=True, blank=True)
    check_out = models.TimeField(null=True, blank=True)

    class Meta:
        unique_together = ('employee', 'date')

    def __str__(self):
        return f"{self.employee.full_name} - {self.date}"


class Leave(models.Model):
    TYPE_CHOICES = [
        ('ANNUAL', 'Annual'),
        ('SICK', 'Sick'),
        ('UNPAID', 'Unpaid'),
    ]
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
    ]

    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='leaves')
    type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    start_date = models.DateField()
    end_date = models.DateField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PENDING')

    def __str__(self):
        return f"{self.employee.full_name}: {self.type} ({self.start_date} → {self.end_date})"