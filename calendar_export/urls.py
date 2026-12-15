from django.urls import path

from . import views

urlpatterns = [path("ankommen-deadlines.ics", views.download, name="calendar_download")]
