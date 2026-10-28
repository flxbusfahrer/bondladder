from django.core.management.base import BaseCommand, CommandError

from products import loader


class Command(BaseCommand):
    help = "Load the newest product snapshot from 03_input/products/ (idempotent)."

    def add_arguments(self, parser):
        parser.add_argument("--force", action="store_true", help="Reload even if the files are unchanged.")

    def handle(self, *args, force=False, **options):
        try:
            snapshot, created = loader.load(force=force)
        except loader.SnapshotError as exc:
            raise CommandError(str(exc))
        if snapshot.report.get("blocked"):
            self.stderr.write(self.style.WARNING(f"Snapshot blocked: {snapshot.report['blocked']}"))
        elif created and options["verbosity"]:
            skipped = len(snapshot.report.get("skipped", []))
            self.stdout.write(self.style.SUCCESS(
                f"Loaded {snapshot.row_count} products ({snapshot.kind}, as of {snapshot.as_of}); {skipped} rows skipped."
            ))
