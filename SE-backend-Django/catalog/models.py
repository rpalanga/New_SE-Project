import re
from django.db import models
from django.utils import timezone
from django.utils.text import slugify


class Category(models.Model):
    
    name = models.CharField(max_length=255)
    # Nome in inglese, facoltativo.
    # blank=True: il form accetta il campo vuoto.
    # Niente null=True: per i testi, "vuoto" vale "" (consiglio della documentazione di Django).
    # Niente default: le righe che esistono già ricevono "" in automatico, perché blank=True senza null.
    name_en = models.CharField('nome (inglese)', max_length=255,blank=True)
     # Slug italiano: la parte finale dell'URL (/categorie/sedie).
    # editable=False: non compare nei form, lo genera save().
     # unique=True: due categorie non possono avere lo stesso URL.
    # Niente null: la migrazione 0008 l'ha riempito per tutte le righe esistenti.
    slug = models.SlugField(max_length=255, unique=True, editable=False)
    # Slug inglese (/en/categories/chairs). Resta NULL se name_en è vuoto.
    # null=True anche alla fine: più NULL convivono in un campo unique, più "" no.
    slug_en = models.SlugField('slug (inglese)', max_length=255, unique=True, null=True, blank=True, editable=False)
    # Descrizioni per il banner della pagina categoria (facoltative, "" se vuote).
    description = models.TextField('descrizione', blank=True)
    description_en = models.TextField('descrizione (inglese)', blank=True)
    img = models.ImageField(upload_to='categories/',max_length=255, null=True, blank=True)
    code = models.CharField(max_length=10, unique= True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'categoria'
        verbose_name_plural = 'categorie'
        ordering = ['id']
        
    def __str__(self):
        return self.name
    
    def _unique_slug(self, value, field):
        """Restituisce slugify(value) reso unico sul campo `field` ("slug" o "slug_en")."""
        # slugify("Più Pouf & Sgabelli") -> "piu-pouf-sgabelli"
        # `or self.code.lower()`: se il nome è fatto solo di simboli, slugify dà "" -> ripiego sul codice
        base = slugify(value) or self.code.lower()
        slug = base
        number = 2
        # **{field: slug} = filter(slug=slug) oppure filter(slug_en=slug):
        # il nome del campo arriva da una variabile, quindi si passa un dizionario "spacchettato".
        # exclude(pk=self.pk): non confrontarti con te stesso (serve quando la categoria esiste già).
        while Category.objects.filter(**{field: slug}).exclude(pk=self.pk).exists():
            # "sedie" esiste già -> prova "sedie-2", poi "sedie-3", ...
            slug = f"{base}-{number}"
            number += 1
        return slug
    
    def save(self, *args, **kwargs):
        # Solo se manca: lo slug è l'URL pubblico, una volta creato NON cambia
        # (anche se poi correggi il nome, i link condivisi restano validi).
        if not self.slug:
            self.slug = self._unique_slug(self.name, "slug")
        # Lo slug inglese nasce solo quando c'è name_en; altrimenti resta None (NULL).
        # Se aggiungi name_en più tardi dalla dashboard, nasce al salvataggio successivo.
        if not self.slug_en and self.name_en:
            self.slug_en = self._unique_slug(self.name_en, "slug_en")

        super().save(*args, **kwargs)
    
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
        ordering = ['code']
        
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
    

    


