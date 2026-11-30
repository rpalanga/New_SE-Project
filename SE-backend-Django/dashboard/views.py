from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.shortcuts import redirect
from django.db.models import Count, Q
from django.utils import timezone

from django.urls import reverse_lazy 

from django.views.generic import TemplateView, ListView, CreateView, UpdateView, DeleteView, DetailView
from django.views import View
from django.http import HttpResponse

from .forms import CategoryForm, ProductForm, ContactForm, ProfileForm

from catalog.models import Category, Product
from contacts.models import Client, Contact

from django.contrib.messages.views import SuccessMessageMixin

from django.utils.dateparse import parse_date

from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.views import PasswordChangeView




# ricorda che LoginRequired va prima perchè deve controllare se l'user è loggato


class HomeView(LoginRequiredMixin, TemplateView):
    template_name = "dashboard/home.html"

    def get_context_data(self, **kwargs):
        # super() = il contesto di base (view, ecc.); poi aggiungiamo i nostri dati
        context = super().get_context_data(**kwargs)

        context["products_count"] = Product.objects.count()
        context["categories_count"] = Category.objects.count()
        #'da leggere' richiesta mai aperte 
        context["unread_clients_count"] = Client.objects.filter(read_at__isnull=True).count()

        # Le ultime 10 richieste collegando gli items ai clients riordinandoli dal più recente
        context["latest_clients"] = (
            Client.objects.annotate(items_count=Count("items"))
            .prefetch_related("items__product")
            .order_by("-created_at")[:10]
        )
        return context


class CategoryListView(LoginRequiredMixin, ListView):
    # senza dichiarare il template_name Django chiamerebbe catalog/category_list.html
    template_name = "dashboard/categories/list.html"
    # invece di richiamare nel for object_list lo chiameremo categories
    context_object_name = "categories"

    def get_queryset(self):
        # annotate aggiunge ad ogni categoria il calcolo del products_count
        # filter Q conta solo i prodotti non cancellati e siccome Count
        # non passa objects bisogna impostare il filtro qui
        return Category.objects.annotate(
            products_count=Count(
                "products", filter=Q(products__deleted_at__isnull=True)
            )).order_by("name")
        
class CategoryCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    model = Category
    form_class = CategoryForm
    template_name = "dashboard/categories/form.html"
    success_url = reverse_lazy("dashboard:category_list")
    # super() = il contesto di base (view, ecc.); poi aggiungiamo i nostri dati
    success_message = 'Categoria "%(name)s" creata. '
    
    
class CategoryUpdateView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    model = Category
    form_class = CategoryForm
    template_name = "dashboard/categories/form.html"
    success_url = reverse_lazy("dashboard:category_list")
    success_message = 'Categoria "%(name)s" aggiornata. '
    
    def form_valid(self, form):
        
        old_img = Category.objects.get(pk=self.object.pk).img
        response = super().form_valid(form)
        
        if "img" in form.changed_data and old_img:
            old_img.delete(save=False)
        return response
    
class CategoryDeleteView(LoginRequiredMixin, DeleteView):
    model = Category
    success_url = reverse_lazy("dashboard:category_list")
    http_method_names = ["post"]
    
    def form_valid(self, form):
        category = self.object
        
        if Product.all_objects.filter(category=category).exists():
            messages.error(
                self.request,
                f'Impossibile eliminare "{category.name}": ha dei prodotti collegati a questa categoria. Spostali o eliminali prima di procedere.',
            )
            
            return redirect(self.success_url)
        
        img = category.img
        name = category.name
        response = super().form_valid(form)
        if img:
            img.delete(save=False)
        messages.success(self.request, f'Categoria "{name}" eliminata.')
        return response
    
class ClientMarkReadView(LoginRequiredMixin, View):
    # Solo Post segna come messaggio letto e cambia il DB, un GET non deve farlo
    http_method_names = ['post']
    
    def post(self, request, pk):
        # filter + update = 1 sola query UPDATE, senza caricare l'oggetto.
        # read_at__isnull=True = la data si scrive solo la PRIMA volta (riaprendola non cambia).
        # update() non chiama save() → updated_at non cambia: leggere non è modificare.
        Client.objects.filter(pk=pk, read_at__isnull=True).update(read_at=timezone.now())
        #204 = letto ma nessun contenuto da restituire
        return HttpResponse(status=204)
    
        
# ======== Sezione Prodotti ========

class ProductListView(LoginRequiredMixin, ListView):
    template_name = "dashboard/products/list.html"
    context_object_name = "products"
    paginate_by = 10
    
    def get_queryset(self):
        # objects = solo prodotti NON cancellati (manager del soft delete).
        # select_related("category") = JOIN: nome categoria nella STESSA query (senza, 1 query per riga)
        queryset = Product.objects.select_related("category").order_by("code")
        # request.GET = parametri dopo "?" nell'URL; get(..., "") = stringa vuota se manca.
        # Li salvo in self per riusarli in get_context_data (pillola attiva, testo nel campo).
        self.selected_category = self.request.GET.get("categoria","")
        # strip toglie gli spazi
        self.search = self.request.GET.get("q","").strip()
        # isdigit filtro solo se è un numero 
        if self.selected_category.isdigit():
            queryset = queryset.filter(category_id=self.selected_category)
            # icontains = "contiene", senza distinguere maiuscole/minuscole.
            # Q(...) | Q(...) = OR: il nome contiene il testo OPPURE il codice lo contiene
        if self.search:
            queryset = queryset.filter(Q(name__icontains=self.search) | Q(code__icontains=self.search))
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["categories"] = (
            Category.objects
            .annotate(products_count=Count("products",
            filter=Q(products__deleted_at__isnull=True)))
            .order_by('name')
            )
        context["total_products"] = Product.objects.count()
        context["selected_category"] = self.selected_category
        context["search"] = self.search
        return context

class ProductCreateView(LoginRequiredMixin,SuccessMessageMixin, CreateView):
    model = Product
    form_class = ProductForm
    template_name = "dashboard/products/form.html"
    success_url = reverse_lazy("dashboard:product_list")        
    success_message = 'Prodotto "%(name)s" creato con successo. '
    
    def get_initial(self):
        initial = super().get_initial()
        category = self.request.GET.get("categoria", "")
        # isdigit ingora i valori non numerici 
        if category.isdigit():
            initial["category"] = category
        return initial
             
        
            
class ProductUpdateView(LoginRequiredMixin,SuccessMessageMixin, UpdateView):
    
    model = Product
    form_class = ProductForm
    template_name = "dashboard/products/form.html"
    success_url = reverse_lazy("dashboard:product_list")
    success_message = 'Prodotto "%(name)s" aggiornato. '
    
    def form_valid(self, form):
        
        old_img = Product.objects.get(pk=self.object.pk).img
        response = super().form_valid(form)
        
        if 'img' in form.changed_data and old_img:
            old_img.delete(save=False)
        return response
        
        
class ProductDeleteView(LoginRequiredMixin, DeleteView):
    model = Product
    success_url = reverse_lazy("dashboard:product_list")
    http_method_names = ["post"]
    
    def form_valid(self, form):
        
        name = self.object.name
        response = super().form_valid(form)
        # Immagine NON cancellata: il prodotto si può ripristinare con restore()
        messages.success(self.request, f"Prodotto «{name}» eliminato.")
        return response
    
class ProductDetailView(LoginRequiredMixin, DetailView):
    template_name = "dashboard/products/detail.html"
    context_object_name = "product"
    # Product.objects = solo NON cancellati → un prodotto soft-deleted dà 404 (come nell'UpdateView)
    # select_related = nome categoria nella stessa query
    # requests_count = in quante richieste dei clienti compare (related_name="client_items" su ClientItem)
    queryset = (
        Product.objects
        .select_related("category")
        .annotate(requests_count=Count("client_items"))
    )
        
        
# ======= Sezione dei Clienti ==========

def parse_date_or_none(value):
    """Converte "2026-12-24" in date. Restituisce None se è vuota o non valida."""
    try:
        #None se il formato è sbagliato 
        return parse_date(value)
    except ValueError:
        # formato giusto ma data impossibile (es. 2026-30-30)
        return None
    
class ClientListView(LoginRequiredMixin,ListView):
    template_name = "dashboard/clients/list.html"
    context_object_name = "clients"
    paginate_by = 10
    
    def get_queryset(self):
        #items_count per quanti prodotto ha richiesto il cliente
        queryset = (
            Client.objects
            .annotate(items_count=Count("items"))
            .order_by("-created_at")
        )
        
        # Leggere i parametri del Get e li salvo in self
        
        self.search = self.request.GET.get("q", "").strip()
        self.date_from = self.request.GET.get("dal","")
        self.date_to = self.request.GET.get("al","")
        # True solo se nell'URL c'è ?stato=da_leggere
        self.unread = self.request.GET.get("stato") == "da_leggere"
        
        if self.search:
            queryset = queryset.filter(
                Q(client_name__icontains=self.search) | Q(client_email__icontains=self.search))
        # Filtro date sull'EVENTO (non sulla data di arrivo della richiesta)
        # gte = maggiore o uguale ("dal"), lte = minore o uguale ("al"): gli estremi sono inclusi
        date_from = parse_date_or_none(self.date_from)
        if date_from:
            queryset = queryset.filter(event_date__gte=date_from)
        date_to = parse_date_or_none(self.date_to)
        if date_to:
            queryset = queryset.filter(event_date__lte=date_to)

        # "Da leggere" = read_at vuoto (richiesta mai aperta)
        if self.unread:
            queryset = queryset.filter(read_at__isnull=True)

        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Conteggi per le pillole: valgono sempre su TUTTE le richieste, non solo su quelle filtrate
        context["total_clients"] = Client.objects.count()
        context["unread_count"] = Client.objects.filter(read_at__isnull=True).count()
        context["search"] = self.search
        context["date_from"] = self.date_from
        context["date_to"] = self.date_to
        context["unread"] = self.unread
        return context


        
class ClientDetailView(LoginRequiredMixin, DetailView):
    template_name = "dashboard/clients/detail.html"
    context_object_name = "client"
    
    queryset = Client.objects.prefetch_related("items__product")
    
    def get_object(self, queryset = None):
        
        client = super().get_object(queryset)
        
        if client.read_at is None:
            client.read_at = timezone.now()
            # update_fields = UPDATE solo di read_at: updated_at resta com'era (leggere non è modificare)
            client.save(update_fields=["read_at"])
        return client


# ======== Sezione Recapiti (Contact = recapiti aziendali del footer) ========
# NB: in contacts/views.py esiste già un ContactListView (API DRF). Sono in moduli diversi,
# quindi non si scontrano; qui usiamo comunque nomi con "Dashboard" per non confonderli.


class ContactDashboardListView(LoginRequiredMixin,ListView):
    model = Contact
    template_name = "dashboard/contacts/list.html"
    context_object_name = "contacts"
    ordering = ["name"] 
    
class ContactCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    model = Contact
    form_class = ContactForm
    template_name = "dashboard/contacts/form.html"
    success_url = reverse_lazy("dashboard:contact_list")
    success_message = 'Recapito "%(name)s" creato.'
    
class ContactUpdateView(LoginRequiredMixin,SuccessMessageMixin, UpdateView):
    model = Contact
    form_class = ContactForm
    template_name = "dashboard/contacts/form.html"
    success_url = reverse_lazy("dashboard:contact_list")
    success_message = 'Recapito "%(name)s" aggiornato.'
    
class ContactDeleteView(LoginRequiredMixin, DeleteView):
    model = Contact
    success_url = reverse_lazy("dashboard:contact_list")
    http_method_names  = ["post"]
    
    def form_valid(self, form):
        name = self.object.name
        response = super().form_valid(form)
        messages.success(self.request, f'Recapito "{name}" eliminato')
        return response



# ======== Profilo: dati personali + cambio password nella STESSA pagina ========

class ProfileUpdateView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    form_class = ProfileForm
    template_name = "dashboard/profile.html"
    success_url = reverse_lazy("dashboard:profile")
    # %(username)s = preso da cleaned_data: il cliente legge subito con cosa accederà
    success_message = 'Dati aggiornati. Per accedere usa il nome utente "%(username)s".'

    def get_object(self, queryset=None):
        # Niente pk nell'URL: si modifica SEMPRE e SOLO l'utente loggato
        return self.request.user

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # "form" di questa vista = dati personali → nel template si chiama profile_form
        context["profile_form"] = context["form"]
        # l'altra card: form password VUOTO (vuole l'utente come primo argomento)
        context["password_form"] = PasswordChangeForm(self.request.user)
        return context


class ProfilePasswordView(LoginRequiredMixin, SuccessMessageMixin, PasswordChangeView):
    # Eredita TUTTO da Django: controllo vecchia password, validatori,
    # update_session_auth_hash (= resti connesso). Cambiamo solo template e destinazione.
    template_name = "dashboard/profile.html"
    success_url = reverse_lazy("dashboard:profile")
    success_message = "Password cambiata. Sei ancora connesso."
    # Ci arriva solo il form della pagina Profilo: niente GET
    http_method_names = ["post"]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # "form" di questa vista = PasswordChangeForm (con eventuali errori) → password_form
        context["password_form"] = context["form"]
        # l'altra card: dati attuali dell'utente, senza errori
        context["profile_form"] = ProfileForm(instance=self.request.user)
        return context


            
     