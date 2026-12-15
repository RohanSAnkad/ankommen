from django.urls import path

from . import step_views

urlpatterns = [
    path("", step_views.step_list, name="step_list"),
    path("<slug:slug>/", step_views.step_detail, name="step_detail"),
]
