from django.urls import include, path
from portfolio.file_views import serve_database_file
from django.contrib import admin
urlpatterns = [
    path('admin/', admin.site.urls),
    path("dashboard/", include("dashboard.urls")),
    path("", include("analytics.urls")),
    path("", include("portfolio.urls")),
    path("db-media/<path:name>", serve_database_file, name="database_file"),
]
