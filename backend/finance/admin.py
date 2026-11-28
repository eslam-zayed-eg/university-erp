from django.contrib import admin
from .models import Invoice, Payment, Salary


class PaymentInline(admin.TabularInline):
    model = Payment
    extra = 0


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ('id', 'student', 'semester', 'amount', 'due_date', 'status')
    list_filter = ('status', 'semester')
    search_fields = ('student__applicant__full_name',)
    readonly_fields = ('status',)
    inlines = [PaymentInline]


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('id', 'invoice', 'amount', 'pay_date', 'method')
    list_filter = ('method',)


@admin.register(Salary)
class SalaryAdmin(admin.ModelAdmin):
    list_display = ('employee', 'month', 'base_salary', 'deductions', 'net_salary')
    list_filter = ('month',)
    readonly_fields = ('net_salary',)