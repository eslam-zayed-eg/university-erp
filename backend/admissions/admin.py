from django.contrib import admin
from .models import Program, Applicant, Application


@admin.register(Program)
class ProgramAdmin(admin.ModelAdmin):
    list_display = ('name', 'department', 'tuition_fee', 'capacity')
    search_fields = ('name', 'department')


@admin.register(Applicant)
class ApplicantAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'national_id', 'high_school_score', 'status')
    list_filter = ('status',)
    search_fields = ('full_name', 'national_id', 'phone')


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ('applicant', 'program', 'apply_date', 'decision')
    list_filter = ('decision', 'program')
    search_fields = ('applicant__full_name', 'applicant__national_id')