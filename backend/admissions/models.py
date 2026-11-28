from django.db import models


class Program(models.Model):
    name = models.CharField(max_length=150)
    department = models.CharField(max_length=150)
    tuition_fee = models.DecimalField(max_digits=10, decimal_places=2)
    capacity = models.PositiveIntegerField(default=100)

    def __str__(self):
        return self.name


class Applicant(models.Model):
    STATUS_CHOICES = [
        ('NEW', 'New'),
        ('UNDER_REVIEW', 'Under Review'),
        ('ACCEPTED', 'Accepted'),
        ('REJECTED', 'Rejected'),
    ]

    full_name = models.CharField(max_length=200)
    national_id = models.CharField(max_length=14, unique=True)
    birth_date = models.DateField()
    phone = models.CharField(max_length=20)
    email = models.EmailField(blank=True)
    high_school_score = models.DecimalField(max_digits=5, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='NEW')

    def __str__(self):
        return self.full_name


class Application(models.Model):
    DECISION_CHOICES = [
        ('PENDING', 'Pending'),
        ('ACCEPTED', 'Accepted'),
        ('REJECTED', 'Rejected'),
    ]

    applicant = models.ForeignKey(Applicant, on_delete=models.CASCADE, related_name='applications')
    program = models.ForeignKey(Program, on_delete=models.CASCADE, related_name='applications')
    apply_date = models.DateField(auto_now_add=True)
    decision = models.CharField(max_length=20, choices=DECISION_CHOICES, default='PENDING')

    def __str__(self):
        return f"{self.applicant} -> {self.program}"