from django.core.management.base import BaseCommand
from django.utils import timezone
from agencies.models import Agency
from users.models import AgencyUser
from clients.models import Client
import uuid


class Command(BaseCommand):
    help = 'Создать демо данные для Circle Agency Platform'

    def handle(self, *args, **options):
        self.stdout.write('🚀 Создание демо данных...')

        # Проверяем, есть ли уже данные
        if Agency.objects.exists():
            self.stdout.write(self.style.WARNING('⚠️ Данные уже существуют. Очищаем старые данные...'))
            Agency.objects.all().delete()
            AgencyUser.objects.all().delete()
            Client.objects.all().delete()

        # Создаем агентства
        agency1 = Agency.objects.create(
            name="GoTravel Uzbekistan",
            legal_name="ООО \"GoTravel Uzbekistan\"",
            description="Ведущее туристическое агентство Узбекистана",
            tax_number="123456789",
            phone="+998901234567",
            email="info@gotravel.uz",
            address="ул. Амира Темура, 123, Ташкент",
            city="Ташкент",
            subscription_plan="premium",
            commission_rate=15.00,
            is_active=True,
            is_verified=True
        )

        agency2 = Agency.objects.create(
            name="Vezdekhod Travel",
            legal_name="ООО \"Везделход Трэвел\"",
            description="Молодое и динамичное агентство для активного отдыха",
            tax_number="987654321",
            phone="+998907654321",
            email="info@vezdekhod.uz",
            address="ул. Навои, 456, Ташкент",
            city="Ташкент",
            subscription_plan="standard",
            commission_rate=12.00,
            is_active=True,
            is_verified=True
        )

        self.stdout.write(f'✅ Создано {Agency.objects.count()} агентств')

        # Создаем пользователей
        user1 = AgencyUser.objects.create_user(
            username="senior_gotravel",
            email="alisher@gotravel.uz",
            password="demo123",
            first_name="Алишер",
            last_name="Каримов",
            agency=agency1,
            role="senior_manager",
            phone="+998901234567"
        )

        user2 = AgencyUser.objects.create_user(
            username="manager_gotravel1",
            email="madina@gotravel.uz", 
            password="demo123",
            first_name="Мадина",
            last_name="Усманова",
            agency=agency1,
            role="manager",
            phone="+998901234568"
        )

        user3 = AgencyUser.objects.create_user(
            username="senior_vezdekhod",
            email="doniyor@vezdekhod.uz",
            password="demo123",
            first_name="Дониёр", 
            last_name="Ахmedов",
            agency=agency2,
            role="senior_manager",
            phone="+998907654321"
        )

        self.stdout.write(f'✅ Создано {AgencyUser.objects.count()} пользователей')

        # Создаем клиентов
        client1 = Client.objects.create(
            agency=agency1,
            created_by=user1,
            first_name="Анвар",
            last_name="Салимов",
            phone="+998901111111",
            email="anvar.salimov@gmail.com",
            city="Ташкент",
            segment="regular",
            preferred_communication="phone",
            notes="Постоянный клиент, предпочитает исторические туры"
        )

        client2 = Client.objects.create(
            agency=agency1,
            created_by=user2,
            first_name="Ольга",
            last_name="Петрова",
            phone="+998902222222",
            email="olga.petrova@mail.ru",
            city="Ташкент",
            segment="vip",
            preferred_communication="email",
            notes="VIP клиент, интересуется люксовыми турами"
        )

        client3 = Client.objects.create(
            agency=agency2,
            created_by=user3,
            first_name="Азиз",
            last_name="Турсунов",
            phone="+998903333333",
            email="aziz.tursunov@outlook.com",
            city="Самарканд",
            segment="new",
            preferred_communication="phone",
            notes="Молодой активный турист, интересуется треккингом"
        )

        self.stdout.write(f'✅ Создано {Client.objects.count()} клиентов')

        # Создаем супер-пользователя Circle
        admin_user = AgencyUser.objects.create_superuser(
            username="circle_admin",
            email="admin@circles.uz",
            password="admin123",
            first_name="Админ",
            last_name="Circle",
            agency=agency1  # Привязываем к первому агентству
        )

        self.stdout.write('✅ Создан супер-пользователь: circle_admin / admin123')

        self.stdout.write(
            self.style.SUCCESS(
                '\n🎉 Демо данные успешно созданы!\n'
                '\n📊 Статистика:'
                f'\n   • Агентства: {Agency.objects.count()}'
                f'\n   • Пользователи: {AgencyUser.objects.count()}'
                f'\n   • Клиенты: {Client.objects.count()}'
                '\n\n🔑 Учетные данные:'
                '\n   • Супер-админ: circle_admin / admin123'
                '\n   • Менеджер GoTravel: senior_gotravel / demo123'
                '\n   • Менеджер Vezdekhod: senior_vezdekhod / demo123'
                '\n\n▶️ Запустите сервер: python manage.py runserver 8002'
                '\n🌐 Админка: http://localhost:8002/admin/'
            )
        )