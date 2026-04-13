from django.apps import AppConfig


class ParfumesConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'parfumes'

    def ready(self):
        import parfumes.signals 
