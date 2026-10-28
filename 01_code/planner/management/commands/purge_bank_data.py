from django.core.management.base import BaseCommand

from planner.models import ImportSession


class Command(BaseCommand):
    help = "Delete imported bank transactions older than 24 hours (run at every start)."

    def handle(self, *args, **options):
        deleted = ImportSession.purge_stale()
        if options["verbosity"] and deleted:
            self.stdout.write(f"Deleted {deleted} stale bank-data records.")
