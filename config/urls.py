from django.contrib import admin
from django.urls import include, path

from roadmap import views as roadmap_views

admin.site.site_header = "Ankommen content administration"
admin.site.site_title = "Ankommen admin"

urlpatterns = [
    path("", roadmap_views.home, name="home"),
    path("admin/", admin.site.urls),
    path("accounts/", include("accounts.urls")),
    path("profile/", include("profiles.urls")),
    path("roadmap/", include("roadmap.urls")),
    path("calendar/", include("calendar_export.urls")),
    path("steps/", include("roadmap.step_urls")),
    path("health/", roadmap_views.health, name="health"),
]
