from django.db import models
from catalog.models import Product
from django.core.validators import MinValueValidator

class Contact(models.Model):
    name = models.CharField(max_length=255)
    email = models.EmailField(max_length=255)
    cell = models.CharField(max_length=20)
    address = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'contatto'
        verbose_name_plural = 'contatti'
        
    def __str__(self):
        return self.name

class Client(models.Model):
    client_name = models.CharField(max_length= 255)
    client_surname = models.CharField(max_length=255)
    client_email = models.EmailField(max_length=255)
    event_date = models.DateField()
    client_cell = models.CharField(max_length=20, blank=True)
    message = models.TextField()
     # Quando la richiesta è stata letta in dashboard (aperta la sua modale).
    read_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'cliente'
        verbose_name_plural = 'clienti'
        
    def __str__(self):
        return f"{self.client_name} {self.client_surname} {self.client_email}"
    
    
class ClientItem(models.Model):
    client = models.ForeignKey(
        Client,
        on_delete=models.CASCADE,
        related_name="items",
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name="client_items",
    )
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    
    
    class Meta:
        verbose_name = "prodotto richiesto"
        verbose_name_plural = "prodotti richiesti"
        constraints = [ 
            models.UniqueConstraint(
                fields=["client", "product"],
                name="unique_product_per_client",
                    ),
                ]
        
    def __str__(self):
        return f"{self.product} x {self.quantity}"