from decimal import Decimal

from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Count, Sum
from django.db.models.functions import TruncMonth
from django.shortcuts import render

from admissions.models import Applicant, Application
from academics.models import Student, Course, Registration
from finance.models import Invoice, Payment, Salary
from hr.models import Employee


def _as_float(value):
    return float(value or 0)


@staff_member_required(login_url='/login/')
def dashboard(request):
    user = request.user
    can = {
        'admissions': user.has_perm('admissions.view_applicant'),
        'academics': user.has_perm('academics.view_student'),
        'invoices': user.has_perm('finance.view_invoice'),
        'payments': user.has_perm('finance.view_payment'),
        'salaries': user.has_perm('finance.view_salary'),
        'hr': user.has_perm('hr.view_employee'),
    }
    can['finance'] = can['payments'] or can['salaries']

    context = {'can': can}
    chart_data = {}

    if can['admissions']:
        decision_labels = dict(Application.DECISION_CHOICES)
        rows = list(Application.objects.values('decision').annotate(c=Count('id')))
        context.update(
            applicants=Applicant.objects.count(),
            pending_applications=Application.objects.filter(decision='PENDING').count(),
            recent_applications=Application.objects.select_related('applicant', 'program').order_by('-id')[:6],
        )
        chart_data['applications'] = {
            'labels': [decision_labels[r['decision']] for r in rows],
            'values': [r['c'] for r in rows],
        }

    if can['academics']:
        rows = list(Student.objects.values('program__name').annotate(c=Count('id')))
        context.update(
            students=Student.objects.filter(status='ACTIVE').count(),
            courses=Course.objects.count(),
            registrations=Registration.objects.filter(status='REGISTERED').count(),
        )
        chart_data['programs'] = {
            'labels': [r['program__name'] for r in rows],
            'values': [r['c'] for r in rows],
        }

    if can['hr']:
        context.update(
            employees=Employee.objects.count(),
            faculty=Employee.objects.filter(type='FACULTY').count(),
        )

    if can['payments']:
        revenue = Payment.objects.aggregate(t=Sum('amount'))['t'] or Decimal('0')
        invoiced = Invoice.objects.aggregate(t=Sum('amount'))['t'] or Decimal('0')
        monthly = (
            Payment.objects.annotate(m=TruncMonth('pay_date'))
            .values('m').annotate(t=Sum('amount')).order_by('m')
        )
        context.update(
            revenue=revenue,
            collection_rate=int(revenue / invoiced * 100) if invoiced else 0,
        )
        chart_data['revenue'] = {
            'labels': [r['m'].strftime('%b %Y') for r in monthly],
            'values': [_as_float(r['t']) for r in monthly],
        }

    if can['invoices']:
        status_labels = dict(Invoice.STATUS_CHOICES)
        rows = list(Invoice.objects.values('status').annotate(c=Count('id')))
        context.update(
            unpaid_invoices=Invoice.objects.exclude(status='PAID').count(),
            recent_invoices=Invoice.objects.select_related('student__applicant').order_by('-id')[:6],
        )
        chart_data['invoices'] = {
            'labels': [status_labels[r['status']] for r in rows],
            'values': [r['c'] for r in rows],
        }

    if can['salaries']:
        context['payroll'] = Salary.objects.aggregate(t=Sum('net_salary'))['t'] or Decimal('0')

    context['chart_data'] = chart_data
    return render(request, 'dashboard.html', context)