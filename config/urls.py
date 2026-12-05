<<<<<<< HEAD
from django.shortcuts import redirect
from django.urls import include, path, reverse

from portfolio.file_views import serve_database_file


def legacy_dashboard(request, rest=""):
    """Old /dashboard/... links keep working: send them to the same page under /admin/."""
    target = reverse("dashboard:home") + rest
    if request.META.get("QUERY_STRING"):
        target += "?" + request.META["QUERY_STRING"]
    return redirect(target)


urlpatterns = [
    path("admin/", include("dashboard.urls")),
    path("dashboard/", legacy_dashboard),
    path("dashboard/<path:rest>", legacy_dashboard),
=======
from django.urls import include, path
from portfolio.file_views import serve_database_file
from django.contrib import admin
urlpatterns = [
    path('admin/', admin.site.urls),
    path("dashboard/", include("dashboard.urls")),
>>>>>>> 7cc3f548e500b0e1ad4356e84f481be16f2a890a
    path("", include("analytics.urls")),
    path("", include("portfolio.urls")),
    path("db-media/<path:name>", serve_database_file, name="database_file"),
]
