from django.urls import path

from . import views

urlpatterns = [path("track/click/", views.track_click, name="track_click")]
