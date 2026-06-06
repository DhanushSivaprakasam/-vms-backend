from django.contrib import admin
from django.urls import path

urlpatterns = [
    path('admin/', admin.site.path if hasattr(admin.site, 'path') else admin.site.urls),
]
