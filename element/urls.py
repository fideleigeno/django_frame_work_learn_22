from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("eleeeh.urls")),  # send the rest to eleeeh
]
