from datetime import date
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand

from planner.statements.samples import WRITERS, generate


class Command(BaseCommand):
    help = "Write synthetic bank exports (fictional data) to 03_input/samples/ for demos."

    def handle(self, *args, **options):
        target = Path(settings.PROJECT_ROOT) / "03_input" / "samples"
        target.mkdir(parents=True, exist_ok=True)
        transactions = generate(end=date.today())
        for name, writer in WRITERS.items():
            (target / name).write_bytes(writer(transactions))
        self.stdout.write(self.style.SUCCESS(f"Wrote {len(WRITERS)} sample files to {target}"))
