"""Load or refresh the verified Berlin step catalogue.

Idempotent: running it again updates existing rows by slug, so it is safe to
run on every container start.
"""

from django.core.management.base import BaseCommand
from django.db import transaction

from catalog.models import Authority, Document, Step, load_specs
from catalog.seed_data import AUTHORITIES, LAST_VERIFIED, STEPS
from domain import order_steps


class Command(BaseCommand):
    help = "Load the Berlin step catalogue (safe to run repeatedly)."

    @transaction.atomic
    def handle(self, *args, **options):
        authorities = {}
        for key, (name, website) in AUTHORITIES.items():
            authorities[key], _ = Authority.objects.update_or_create(name=name, defaults={"website": website})

        rows = {}
        for data in STEPS:
            rows[data["slug"]], _ = Step.objects.update_or_create(
                slug=data["slug"],
                defaults={
                    "title": data["title"],
                    "summary": data["summary"],
                    "description": data["description"],
                    "authority": authorities[data["authority"]],
                    "cost": data["cost"],
                    "tips": data.get("tips", ""),
                    "citizenship": data.get("citizenship", "any"),
                    "purpose": data.get("purpose", "any"),
                    "required_flag": data.get("flag", ""),
                    "deadline_anchor": data["anchor"],
                    "deadline_offset_days": data["offset"],
                    "deadline_kind": data["kind"],
                    "deadline_note": data.get("deadline_note", ""),
                    "source_url": data["source"],
                    "last_verified": LAST_VERIFIED,
                    "position": data["position"],
                },
            )

        for data in STEPS:
            step = rows[data["slug"]]
            step.depends_on.set([rows[slug] for slug in data.get("depends_on", [])])
            names = [name for name, _ in data["documents"]]
            # Keep existing documents (and users' ticks on them); remove only obsolete ones.
            step.documents.exclude(name__in=names).delete()
            for position, (name, note) in enumerate(data["documents"]):
                Document.objects.update_or_create(step=step, name=name, defaults={"note": note, "position": position})

        specs, _ = load_specs()
        order_steps(specs)  # raises CycleError, which rolls the transaction back
        self.stdout.write(self.style.SUCCESS(f"Catalogue loaded: {len(STEPS)} steps."))
