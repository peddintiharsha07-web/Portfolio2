from django.urls import path

from . import views

app_name = "dashboard"

urlpatterns = [
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("", views.home, name="home"),
    path("api/stats/", views.api_stats, name="api_stats"),
    path("portfolio/", views.site_settings, {"section": "portfolio"}, name="portfolio"),
    path("settings/", views.site_settings, {"section": "settings"}, name="settings"),
    path("profile/", views.profile, name="profile"),
    path("messages/", views.message_list, name="messages"),
    path("messages/<int:pk>/", views.message_detail, name="message"),
    path("messages/<int:pk>/toggle/", views.message_toggle, name="message_toggle"),
    path("messages/<int:pk>/delete/", views.message_delete, name="message_delete"),
    path("analytics/visitors/", views.visitors, name="visitors"),
    path("analytics/clicks/", views.clicks, name="clicks"),
    path("<slug:key>/", views.resource_list, name="list"),
    path("<slug:key>/new/", views.resource_form, name="create"),
    path("<slug:key>/<int:pk>/edit/", views.resource_form, name="edit"),
    path("<slug:key>/<int:pk>/delete/", views.resource_delete, name="delete"),
]
