from django.db import models

class Contact(models.Model):
    name = models.CharField(max_length=255)
    email = models.EmailField(max_length=255)
    cell = models.CharField(max_length=20)
    address = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'contatto'
        verbose_name_plural = 'contatti'
        
    def __str__(self):
        return self.name

class Client(models.Model):
    client_name = models.CharField(max_length= 255)
    client_email = models.EmailField(max_length=255)
    event_date = models.DateField()
    client_cell = models.CharField(max_length=20, blank=True)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'cliente'
        verbose_name_plural = 'clienti'
        
    def __str__(self):
        return f"{self.client_name} {self.client_email}"
    