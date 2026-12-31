from django.urls import path

from races import views

app_name = "races"

urlpatterns = [
    path("health/", views.health, name="health"),
]
