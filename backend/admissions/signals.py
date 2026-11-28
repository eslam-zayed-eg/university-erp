from datetime import timedelta

from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone

from .models import Application


@receiver(post_save, sender=Application)
def create_student_and_invoice(sender, instance, **kwargs):
    if instance.decision != 'ACCEPTED':
        return

    from academics.models import Student
    from finance.models import Invoice

    student, created = Student.objects.get_or_create(
        applicant=instance.applicant,
        defaults={'program': instance.program},
    )

    if created:
        instance.applicant.status = 'ACCEPTED'
        instance.applicant.save(update_fields=['status'])

        Invoice.objects.create(
            student=student,
            semester='Fall 2026',
            amount=instance.program.tuition_fee,
            due_date=timezone.now().date() + timedelta(days=30),
        )