from django.core.management.base import BaseCommand
from users.permissions import configure_medication_managers

class Command(BaseCommand):
    help = "Создаёт группу кураторов учёта и назначает разрешения."
    def handle(self, *args, **options):
        group = configure_medication_managers()
        self.stdout.write(self.style.SUCCESS(f'Группа «{group.name}» настроена.'))
