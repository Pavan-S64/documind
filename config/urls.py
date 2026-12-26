from django.contrib import admin
from django.urls import include, path
from documents.views import dashboard_view

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("accounts.urls")),
    path("documents/", include("documents.urls")),
    path("chat/", include("chat.urls")),
    path("dashboard/", dashboard_view, name="dashboard"),
    path("", dashboard_view, name="home"),
]