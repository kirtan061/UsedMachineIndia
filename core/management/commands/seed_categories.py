from django.core.management.base import BaseCommand

from listings.models import Category

DEFAULT_CATEGORIES = [
    ("CNC & Lathe Machines", "Turning centers, CNC lathes, and precision machining equipment."),
    ("Milling & Drilling", "VMC, universal milling machines, and radial drills."),
    ("Hydraulic Presses", "Power presses, C-frame presses, and metal forming units."),
    ("Packaging Machinery", "Sealing, filling, labeling, and automated packing lines."),
    ("Plastic & Injection Molding", "Injection molding machines, extruders, and grinders."),
    ("Textile Machinery", "Looms, dyeing units, and spinning machines."),
    ("Welding & Fabrication", "MIG/TIG welders, plasma cutters, and shearing machines."),
    ("Material Handling", "Forklifts, EOT cranes, conveyors, and pallet trucks."),
]


class Command(BaseCommand):
    help = "Seed default industrial machinery categories (idempotent, no credentials)."

    def handle(self, *args, **options):
        created = 0
        for name, description in DEFAULT_CATEGORIES:
            _, was_created = Category.objects.get_or_create(
                name=name,
                defaults={"description": description},
            )
            if was_created:
                created += 1
        self.stdout.write(self.style.SUCCESS(f"Seed complete. Added {created} new categories ({Category.objects.count()} total)."))
