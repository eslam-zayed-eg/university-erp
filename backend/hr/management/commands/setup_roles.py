from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand

# كل دور: الـ apps اللي يقدر يتعامل معاها بالكامل
ROLES = {
    'Registrar': ['admissions', 'academics'],
    'Finance Officer': ['finance'],
    'HR Officer': ['hr'],
}

# صلاحيات قراءة فقط على جداول من أقسام تانية (الـ Finance محتاج يشوف الطلبة والموظفين)
READ_ONLY = {
    'Finance Officer': [('academics', 'student'), ('hr', 'employee')],
    'Registrar': [('finance', 'invoice')],
}


class Command(BaseCommand):
    help = 'Create role groups and assign permissions'

    def handle(self, *args, **options):
        for role, apps in ROLES.items():
            group, _ = Group.objects.get_or_create(name=role)
            perms = list(Permission.objects.filter(content_type__app_label__in=apps))

            for app_label, model in READ_ONLY.get(role, []):
                perms += list(Permission.objects.filter(
                    content_type__app_label=app_label,
                    codename=f'view_{model}',
                ))

            group.permissions.set(perms)
            self.stdout.write(self.style.SUCCESS(f'{role}: {len(perms)} permissions'))