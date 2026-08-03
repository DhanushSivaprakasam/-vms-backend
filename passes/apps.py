from django.apps import AppConfig


class PassesConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'passes'


class VisitorsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "visitors"

    def ready(self):
        import visitors.signals  # noqa: F401
