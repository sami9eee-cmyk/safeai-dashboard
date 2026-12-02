from django.urls import path
from usage import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("api/usage/", views.usage_api, name="usage_api"),
]
