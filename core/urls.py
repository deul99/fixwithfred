from django.urls import path
from . import views

app_name = "core"

urlpatterns = [
    path("", views.home, name="home"),
    path("quote/new/", views.quote_create, name="quote_create"),
    path("quote/", views.quote_list, name="quote_list"),
    path("recent/", views.recent_jobs, name="recent_jobs"),
]
