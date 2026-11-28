from django.contrib import admin
from .models import Student, Course, CourseOffering, Registration, Grade


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('id', 'applicant', 'program', 'gpa', 'status')
    list_filter = ('status', 'program')
    search_fields = ('applicant__full_name', 'applicant__national_id')


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('code', 'title', 'credit_hours', 'program')
    list_filter = ('program',)
    search_fields = ('code', 'title')


@admin.register(CourseOffering)
class CourseOfferingAdmin(admin.ModelAdmin):
    list_display = ('course', 'semester', 'instructor', 'room', 'schedule')
    list_filter = ('semester',)


@admin.register(Registration)
class RegistrationAdmin(admin.ModelAdmin):
    list_display = ('student', 'offering', 'reg_date', 'status')
    list_filter = ('status', 'offering__semester')


@admin.register(Grade)
class GradeAdmin(admin.ModelAdmin):
    list_display = ('registration', 'mark', 'letter_grade')