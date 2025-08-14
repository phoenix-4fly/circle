"""
Django management команда для автоматического обновления статусов туров
Использование: python manage.py update_tour_statuses
"""

from django.core.management.base import BaseCommand
from django.utils import timezone
from apps.tours.models import TourSession, Tour
from datetime import date


class Command(BaseCommand):
    help = 'Автоматически обновляет статусы туров и сессий на основе дат'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Показать изменения без сохранения в базу',
        )

    def handle(self, *args, **options):
        dry_run = options['dry_run']
        today = date.today()
        
        self.stdout.write(
            self.style.SUCCESS(f'🔍 Проверка статусов туров на {today}')
        )
        
        # 1. Находим завершенные сессии туров
        completed_sessions = TourSession.objects.filter(
            date_end__lt=today,  # Дата окончания прошла
            is_active=True       # Еще активные
        )
        
        sessions_updated = 0
        tours_affected = set()
        
        for session in completed_sessions:
            if dry_run:
                self.stdout.write(
                    f'📅 [DRY RUN] Деактивировать сессию: {session.tour.title} '
                    f'({session.date_start} - {session.date_end})'
                )
            else:
                session.is_active = False
                session.save()
                self.stdout.write(
                    f'✅ Деактивирована сессия: {session.tour.title} '
                    f'({session.date_start} - {session.date_end})'
                )
            
            sessions_updated += 1
            tours_affected.add(session.tour.id)
        
        # 2. Проверяем туры у которых больше нет активных сессий
        tours_to_check = Tour.objects.filter(id__in=tours_affected)
        tours_deactivated = 0
        
        for tour in tours_to_check:
            active_sessions_count = tour.sessions.filter(is_active=True).count()
            
            if active_sessions_count == 0 and tour.is_active:
                if dry_run:
                    self.stdout.write(
                        f'🎯 [DRY RUN] Деактивировать тур: {tour.title} '
                        f'(нет активных сессий)'
                    )
                else:
                    tour.is_active = False
                    tour.save()
                    self.stdout.write(
                        f'🎯 Деактивирован тур: {tour.title} '
                        f'(нет активных сессий)'
                    )
                
                tours_deactivated += 1
        
        # 3. Сводка
        self.stdout.write(
            self.style.SUCCESS(
                f'\n📊 ИТОГИ:\n'
                f'   Сессий деактивировано: {sessions_updated}\n'
                f'   Туров деактивировано: {tours_deactivated}\n'
                f'   Режим: {"DRY RUN (без сохранения)" if dry_run else "РЕАЛЬНОЕ ОБНОВЛЕНИЕ"}'
            )
        )
        
        if dry_run:
            self.stdout.write(
                self.style.WARNING(
                    '💡 Для реального обновления запустите команду без --dry-run'
                )
            )