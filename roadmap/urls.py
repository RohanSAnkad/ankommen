from django.urls import path

from . import views

urlpatterns = [
    path("", views.roadmap_list, name="roadmap"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("steps/<slug:slug>/toggle/", views.toggle_step, name="toggle_step"),
    path("documents/<int:pk>/toggle/", views.toggle_document, name="toggle_document"),
]
