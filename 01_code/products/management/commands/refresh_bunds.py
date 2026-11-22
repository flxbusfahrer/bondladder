"""`manage.py refresh_bunds [--no-load]`: fetch new Bund prices, the yield curve and €STR (official sources).

Writes 03_input/products/<today>/ (other files copied from the newest folder) and loads it; see products/refresh.py.
--no-load only writes the folder, so it can be looked at first (`manage.py load_products` then activates it).
"""
from django.core.management.base import BaseCommand, CommandError

from products import loader, refresh


class Command(BaseCommand):
    help = "Fetch new Bund prices, yield curve and €STR, write a new snapshot folder and load it."

    def add_arguments(self, parser):
        parser.add_argument("--no-load", action="store_true", help="Only write the folder, don't activate it.")

    def handle(self, *args, no_load=False, **options):
        try:
            info = refresh.run(load=not no_load)
        except (refresh.RefreshError, loader.SnapshotError) as exc:
            raise CommandError(str(exc)) from exc
        self.stdout.write(
            f"Wrote 03_input/products/{info['folder']}/ (other files from {info['copied_from']}): "
            f"{info['bunds']['count']} Bunds as of {info['bunds']['as_of']}, curve {info['curve']['date']}, "
            f"€STR {info['estr']['value']} % ({info['estr']['date']}).")
        snapshot = info["snapshot"]
        if no_load:
            self.stdout.write("Not loaded (--no-load). Activate it with `manage.py load_products`.")
        elif snapshot.report.get("blocked"):
            self.stdout.write(self.style.WARNING(f"Not activated: {snapshot.report['blocked']}."))
        else:
            jumps = snapshot.report.get("review_yield_jumps", [])
            self.stdout.write(self.style.SUCCESS(
                f"Loaded: {snapshot.row_count} products, {len(snapshot.report.get('skipped', []))} rows skipped"
                + (f", yield jumps over 1 pp to review: {', '.join(jumps)}" if jumps else "") + "."))
