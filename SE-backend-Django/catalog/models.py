import re
from django.db import models
from django.utils import timezone


class Category(models.Model):
    
    name = models.CharField(max_length=255)
    # Nome in inglese, facoltativo.
    # blank=True: il form accetta il campo vuoto.
    # Niente null=True: per i testi, "vuoto" vale "" (consiglio della documentazione di Django).
    # Niente default: le righe che esistono già ricevono "" in automatico, perché blank=True senza null.
    name_en = models.CharField('nome (inglese)', max_length=255,blank=True)
    img = models.ImageField(upload_to='categories/',max_length=255, null=True, blank=True)
    code = models.CharField(max_length=10, unique= True)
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
    # Nome in inglese, facoltativo: se è vuoto, Nuxt mostrerà quello italiano.
    name_en = models.CharField('nome (inglese)', max_length=255,blank=True)
    description = models.TextField()
    # Descrizione in inglese, facoltativa.
    description_en = models.TextField('descrizione (inglese)', blank=True)
    img = models.ImageField( upload_to='products/',max_length=255, null= True, blank=True)
    code = models.CharField(max_length=10, unique=True,blank=True)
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
    
    def save(self, *args, **kwargs):
        if not self.code:
            preff = self.category.code
            # Solo i codici fatti ESATTAMENTE da prefisso + cifre: "SE001" sì, "SED001" no.
            # re.escape protegge da caratteri speciali nel prefisso; ^ e $ = inizio e fine stringa.
            pattern = rf"^{re.escape(preff)}[0-9]+$"
            # values_list(..., flat=True) -> solo i codici, es. ["SE001", "SE999", "SE1000"]
            # all_objects: anche gli eliminati (soft delete), così un codice non viene mai riusato
            codes = Product.all_objects.filter(code__regex=pattern).values_list("code", flat=True)
            # Massimo NUMERICO calcolato in Python: 1000 > 999 (in ordine alfabetico invece no)
            numbers = [int(code[len(preff):]) for code in codes]
            # default=0: se la categoria non ha ancora prodotti, si parte da 1
            number = max(numbers, default=0) + 1
            self.code = f"{preff}{number:03d}"
        
        super().save(*args,**kwargs)
    
    def delete(self, using=None, keep_parents=False):
        self.deleted_at = timezone.now()
        self.save(update_fields=['deleted_at'])
        
    def restore(self):
        self.deleted_at= None
        self.save(update_fields=['deleted_at'])
        
    def hard_delete(self):
        super().delete()
    

    


