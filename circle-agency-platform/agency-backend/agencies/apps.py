from django.apps import AppConfig


class AgenciesConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'agencies'
    verbose_name = 'Турагентства'
    
    def ready(self):
        import agencies.signals  # Подключаем сигналы
