# Generated migration for Agency Platform integration

from django.db import migrations, models
import django.core.validators


class Migration(migrations.Migration):

    dependencies = [
        ('agencies', '0002_initial'),
    ]

    operations = [
        # Добавляем поля для Agency Platform CRM
        migrations.AddField(
            model_name='travelagency',
            name='legal_name',
            field=models.CharField(blank=True, help_text='Полное юридическое название организации', max_length=200, verbose_name='Юридическое название'),
        ),
        migrations.AddField(
            model_name='travelagency',
            name='tax_number',
            field=models.CharField(blank=True, help_text='Идентификационный номер налогоплательщика', max_length=20, verbose_name='ИНН/Налоговый номер'),
        ),
        migrations.AddField(
            model_name='travelagency',
            name='registration_number',
            field=models.CharField(blank=True, help_text='Номер государственной регистрации', max_length=50, verbose_name='Регистрационный номер'),
        ),
        migrations.AddField(
            model_name='travelagency',
            name='website',
            field=models.URLField(blank=True, help_text='Официальный сайт агентства', verbose_name='Веб-сайт'),
        ),
        migrations.AddField(
            model_name='travelagency',
            name='city',
            field=models.CharField(blank=True, help_text='Город расположения агентства', max_length=100, verbose_name='Город'),
        ),
        migrations.AddField(
            model_name='travelagency',
            name='country',
            field=models.CharField(default='Узбекистан', help_text='Страна расположения', max_length=100, verbose_name='Страна'),
        ),
        migrations.AddField(
            model_name='travelagency',
            name='subscription_plan',
            field=models.CharField(choices=[('basic', 'Базовый'), ('standard', 'Стандартный'), ('premium', 'Премиум'), ('enterprise', 'Корпоративный')], default='basic', help_text='Текущий тарифный план агентства', max_length=20, verbose_name='Тарифный план'),
        ),
        migrations.AddField(
            model_name='travelagency',
            name='is_verified',
            field=models.BooleanField(default=False, help_text='Агентство прошло верификацию Circle', verbose_name='Верифицировано'),
        ),
        migrations.AddField(
            model_name='travelagency',
            name='api_key',
            field=models.CharField(blank=True, help_text='Ключ для интеграции с внешними сервисами', max_length=100, verbose_name='API ключ'),
        ),
        migrations.AddField(
            model_name='travelagency',
            name='telegram_bot_token',
            field=models.CharField(blank=True, help_text='Токен телеграм бота для уведомлений', max_length=200, verbose_name='Telegram Bot Token'),
        ),
        migrations.AddField(
            model_name='travelagency',
            name='total_sales',
            field=models.DecimalField(decimal_places=2, default=0, help_text='Общая сумма продаж агентства', max_digits=15, verbose_name='Общие продажи'),
        ),
        migrations.AddField(
            model_name='travelagency',
            name='total_tours',
            field=models.PositiveIntegerField(default=0, help_text='Общее количество созданных туров', verbose_name='Количество туров'),
        ),
        migrations.AddField(
            model_name='travelagency',
            name='total_clients',
            field=models.PositiveIntegerField(default=0, help_text='Общее количество клиентов агентства', verbose_name='Количество клиентов'),
        ),
        
        # Добавляем индексы для производительности
        migrations.RunSQL(
            "CREATE INDEX IF NOT EXISTS idx_agencies_subscription_plan ON agencies_travelagency (subscription_plan);",
            "DROP INDEX IF EXISTS idx_agencies_subscription_plan;"
        ),
        migrations.RunSQL(
            "CREATE INDEX IF NOT EXISTS idx_agencies_is_verified ON agencies_travelagency (is_verified, is_active);",
            "DROP INDEX IF EXISTS idx_agencies_is_verified;"
        ),
    ]