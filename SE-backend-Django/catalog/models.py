from django.db import models
from django.utils import timezone


class Category(models.Model):
    
    name = models.CharField(max_length=255)
    img = models.ImageField(upload_to='categories/',max_length=255, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'categoria'
        verbose_name_plural = 'categorie'
        
    def __str__(self):
        return self.name
    
class ProductManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(deleted_at__isnull= True)
class Product(models.Model):
    name = models.CharField(max_length=255)
    description = models.TextField()
    img = models.ImageField( upload_to='products/',max_length=255, null= True, blank=True)
    available = models.BooleanField(default=True)
    category = models.ForeignKey( Category, on_delete= models.CASCADE, related_name='products')
    created_at = models.DateTimeField(auto_now_add= True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(null= True, blank= True)
    
    objects = ProductManager()
    all_objects = models.Manager()
    
    class Meta:
        verbose_name = 'prodotto'
        verbose_name_plural = 'prodotti'
        
    def __str__(self):
        return self.name
    
    def delete(self, using=None, keep_parents=False):
        self.deleted_at = timezone.now()
        self.save(update_fields=['deleted_at'])
        
    def restore(self):
        self.deleted_at= None
        self.save(update_fields=['deleted_at'])
        
    def hard_delete(self):
        super().delete()
    

    


