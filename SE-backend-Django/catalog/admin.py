from django.contrib import admin

from .models import Category, Product

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['id','name', 'created_at', 'code']
    search_fields = ['name','name_en','code']
    
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['id','name', 'category', 'available', 'deleted_at', 'code']
    list_filter = ['available', 'category', ('deleted_at', admin.EmptyFieldListFilter)]
    search_fields = ['name','name_en','description','description_en', 'code']
    readonly_fields = ['code']
    actions = ['soft_delete', 'restore']
    
    def get_queryset(self, request):
        return Product.all_objects.select_related('category')
    
    def get_actions(self, request):
        actions = super().get_actions(request)
        actions.pop('delete_selected', None)
        return actions
    
    @admin.action(description='Elimina (soft delete) i prodotti selezionati')
    def soft_delete(self, request, queryset):
        for product in queryset:
            product.delete()
            
    @admin.action(description='Ripristina i prodotti selezionati')
    def restore(self, request, queryset):
        for product in queryset:
            product.restore()
