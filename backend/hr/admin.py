from django.contrib import admin
from .models import Department, Employee, Attendance, Leave


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    search_fields = ('name',)


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'job_title', 'department', 'type', 'base_salary')
    list_filter = ('type', 'department')
    search_fields = ('full_name', 'national_id')


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ('employee', 'date', 'check_in', 'check_out')
    list_filter = ('date',)


@admin.register(Leave)
class LeaveAdmin(admin.ModelAdmin):
    list_display = ('employee', 'type', 'start_date', 'end_date', 'status')
    list_filter = ('type', 'status')