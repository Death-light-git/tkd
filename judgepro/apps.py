from django.apps import AppConfig
class JudgeproConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'judgepro'
    def ready(self):
        import judgepro.signals
