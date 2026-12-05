"""Create (or promote) a dashboard administrator without hardcoding any password.

Usage:
  python manage.py create_dashboard_admin --username me --email me@example.com
(the password is asked interactively), or set DASHBOARD_ADMIN_USERNAME / DASHBOARD_ADMIN_EMAIL /
DASHBOARD_ADMIN_PASSWORD in the environment for non-interactive use.
"""
import getpass
import os

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "Create or update a dashboard administrator (staff + superuser)."

    def add_arguments(self, parser):
        parser.add_argument("--username")
        parser.add_argument("--email")

    def handle(self, *a, **o):
        User = get_user_model()
        username = o["username"] or os.environ.get("DASHBOARD_ADMIN_USERNAME") or input("Username: ").strip()
        email = o["email"] or os.environ.get("DASHBOARD_ADMIN_EMAIL", "")
        password = os.environ.get("DASHBOARD_ADMIN_PASSWORD") or getpass.getpass("Password: ")
        if not username or not password:
            raise CommandError("Username and password are required.")
        try:
            validate_password(password)
        except ValidationError as e:
            raise CommandError("; ".join(e.messages))
        user, created = User.objects.get_or_create(username=username, defaults={"email": email})
        user.is_staff = user.is_superuser = user.is_active = True
        if email:
            user.email = email
        user.set_password(password)
        user.save()
        self.stdout.write(self.style.SUCCESS(f"{'Created' if created else 'Updated'} dashboard admin '{username}'."))
