# Main URL file of the Django server (port 8000).
# The FastAPI URLs are not here. They are in fastapi_service/main.py.

from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("shop.urls")),
    # Adds a "Log in" button to the DRF pages in the browser.
    path("api-auth/", include("rest_framework.urls")),
]
