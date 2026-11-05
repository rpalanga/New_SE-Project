from django.contrib import admin

from .models import Client, Contact


@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = ["id", "name", "email", "cell", "address", "created_at"]
    list_filter = ["created_at"]
    search_fields = ["name", "email"]
    date_hierarchy = "created_at"


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ["id", "client_name", "client_email", "client_cell", "client_address", "created_at"]
    list_filter = ["client_name", "client_email"]
    search_fields = ["client_name", "client_email"]
    ordering = ["-created_at"]
    date_hierarchy = "created_at"
    
    def has_add_permission(self, request):
        return False
    def has_change_permission(self, request, obj =None):
        return False
