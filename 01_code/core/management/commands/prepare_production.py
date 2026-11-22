"""Prepare the hosted demo's Postgres database. Run from your laptop once per deploy (see README "Hosted demo").

    DATABASE_URL=... ADMIN_USERNAME=... ADMIN_PASSWORD=... [DEMO_BANK_PASSWORD=...] \
        python manage.py prepare_production

Steps: migrations, cache table, product snapshot (committed demo subset only, never the full local scrapes),
banks/offers/campaigns without demo logins, your admin account and optionally the demo bank login. At the end
it checks that none of the README demo passwords works on this database.
"""
import os

from django.conf import settings
from django.contrib.auth import authenticate
from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError
from django.db import connection

from accounts.models import Institution, User
from core.management.commands.seed import DEMO_USERS

MIN_ADMIN_PASSWORD = 24
MIN_BANK_PASSWORD = 16


class Command(BaseCommand):
    help = "Set up the hosted demo database (Postgres): migrate, cache table, products, seed without demo logins."

    def handle(self, *args, **options):
        if connection.vendor != "postgresql":
            raise CommandError("DATABASE_URL must point to the hosted Postgres database.")
        admin_user = os.environ.get("ADMIN_USERNAME", "").strip()
        admin_password = os.environ.get("ADMIN_PASSWORD", "")
        bank_password = os.environ.get("DEMO_BANK_PASSWORD", "")
        if admin_user and len(admin_password) < MIN_ADMIN_PASSWORD:
            raise CommandError(f"ADMIN_PASSWORD must have at least {MIN_ADMIN_PASSWORD} characters.")
        if bank_password and len(bank_password) < MIN_BANK_PASSWORD:
            raise CommandError(f"DEMO_BANK_PASSWORD must have at least {MIN_BANK_PASSWORD} characters.")

        call_command("migrate", interactive=False, verbosity=1)
        call_command("createcachetable", settings.CACHE_TABLE, verbosity=1)  # explicit: works in any run mode
        call_command("load_products", demo_only=True)
        call_command("seed", production=True)

        if admin_user:
            user, created = User.objects.get_or_create(
                username=admin_user, defaults={"role": User.Role.STAFF, "is_staff": True, "is_superuser": True})
            user.set_password(admin_password)
            user.is_active = user.is_staff = user.is_superuser = True
            user.save()
            self.stdout.write(f"Admin account '{admin_user}' {'created' if created else 'updated'}.")
        if bank_password:
            bank = Institution.objects.get(name="Musterbank AG")
            user, created = User.objects.get_or_create(
                username="demo_bank", defaults={"role": User.Role.ADVERTISER, "institution": bank})
            user.set_password(bank_password)
            user.save()
            self.stdout.write(f"Demo bank login 'demo_bank' {'created' if created else 'updated'}.")

        leaked = [u for u, password, *_ in DEMO_USERS if authenticate(username=u, password=password)]
        if leaked:
            raise CommandError(f"README passwords still work for: {', '.join(leaked)}. Change or delete these "
                               f"accounts before going live.")
        if not User.objects.filter(is_superuser=True).exists():
            self.stderr.write(self.style.WARNING("No admin account yet: set ADMIN_USERNAME and ADMIN_PASSWORD."))
        self.stdout.write(self.style.SUCCESS("Hosted database ready. No README demo password works."))
