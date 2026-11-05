from django.contrib import admin

from .models import Client, Contact


@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = ["id", "name", "email", "cell", "address", "created_at"]
    list_filter = ["name", "email", "created_at"]
    search_fields = ["name", "email", "created_at"]


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ["id", "client_name", "client_email", "client_address", "created_at"]
    list_filter = ["client_name", "client_email", "created_at"]
    search_fields = ["client_name", "client_email", "created_at"]
