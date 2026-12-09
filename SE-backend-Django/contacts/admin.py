from django.contrib import admin

from .models import Client, Contact, ClientItem


@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = ["id", "name", "email", "cell", "address", "created_at"]
    list_filter = ["created_at"]
    search_fields = ["name", "email"]
    date_hierarchy = "created_at"


class ClientItemInline(admin.TabularInline):
    model = ClientItem
    extra = 0
    
@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ["id", "client_name", "client_surname", "client_email", "client_cell", "event_date", "created_at"]
    list_filter = ["created_at"]
    search_fields = ["client_name", "client_surname", "client_email"]
    ordering = ["-created_at"]
    date_hierarchy = "created_at"
    inlines = [ClientItemInline]
    
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj =None):
        return False
    

    

