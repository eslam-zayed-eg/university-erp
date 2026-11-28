from decimal import Decimal

from django.db import models
from django.db.models import Sum
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver

from academics.models import Student
from hr.models import Employee


class Invoice(models.Model):
    STATUS_CHOICES = [
        ('UNPAID', 'Unpaid'),
        ('PARTIAL', 'Partially Paid'),
        ('PAID', 'Paid'),
    ]

    student = models.ForeignKey(Student, on_delete=models.PROTECT, related_name='invoices')
    semester = models.CharField(max_length=20)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    due_date = models.DateField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='UNPAID')

    def __str__(self):
        return f"Invoice {self.id} - {self.student} ({self.semester})"


class Payment(models.Model):
    METHOD_CHOICES = [
        ('CASH', 'Cash'),
        ('CARD', 'Card'),
        ('TRANSFER', 'Bank Transfer'),
    ]

    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name='payments')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    pay_date = models.DateField(auto_now_add=True)
    method = models.CharField(max_length=10, choices=METHOD_CHOICES, default='CASH')

    def __str__(self):
        return f"Payment {self.id} - {self.amount}"


class Salary(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.PROTECT, related_name='salaries')
    month = models.CharField(max_length=7)
    base_salary = models.DecimalField(max_digits=10, decimal_places=2)
    deductions = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    net_salary = models.DecimalField(max_digits=10, decimal_places=2, editable=False, default=0)

    class Meta:
        unique_together = ('employee', 'month')

    def save(self, *args, **kwargs):
        self.net_salary = Decimal(self.base_salary) - Decimal(self.deductions)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.employee.full_name} - {self.month}"


def refresh_invoice_status(invoice):
    total = invoice.payments.aggregate(t=Sum('amount'))['t'] or Decimal('0')
    if total <= 0:
        invoice.status = 'UNPAID'
    elif total < invoice.amount:
        invoice.status = 'PARTIAL'
    else:
        invoice.status = 'PAID'
    invoice.save(update_fields=['status'])


@receiver(post_save, sender=Payment)
@receiver(post_delete, sender=Payment)
def update_invoice_status(sender, instance, **kwargs):
    refresh_invoice_status(instance.invoice)