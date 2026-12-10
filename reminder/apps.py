from django.apps import AppConfig


class ReminderConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'reminder'

def ready():
        print('ghbd5t')
        # Запускаем таймер при старте приложения
        from reminder import start_timer
        start_timer()