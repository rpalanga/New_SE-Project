from django.urls import path
from . import views


urlpatterns = [
    path("contacts", views.ContactListView.as_view()),
    path("clients", views.ClientCreateView.as_view()),
]

