from .mixins import OTPRequiredMixin, SuperuserRequiredMixin
from base64 import b32encode

import qrcode
import qrcode.image.svg

from django.shortcuts import render
from django.utils.decorators import method_decorator
from django.utils.safestring import mark_safe
from django.views.decorators.cache import never_cache

from django_otp import login as otp_login, user_has_device, verify_token
from django_otp.plugins.otp_totp.models import TOTPDevice
from django_otp.plugins.otp_static.models import StaticDevice, StaticToken
from django.shortcuts import resolve_url
from django.utils.http import url_has_allowed_host_and_scheme

from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.shortcuts import redirect
from django.db.models import Count, Q
from django.utils import timezone

from django.urls import reverse_lazy 

from django.views.generic import TemplateView, ListView, CreateView, UpdateView, DeleteView, DetailView
from django.views import View
from django.http import HttpResponse

from .forms import CategoryForm, ProductForm, ContactForm, ProfileForm, OTPTokenForm, OTPVerifyForm, DashboardUserForm

from catalog.models import Category, Product
from contacts.models import Client, Contact

from django.contrib.messages.views import SuccessMessageMixin

from django.utils.dateparse import parse_date

from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.views import PasswordChangeView

from django.conf import settings
from django.contrib.auth import get_user_model




# ricorda che LoginRequired va prima perchè deve controllare se l'user è loggato


class HomeView(OTPRequiredMixin, TemplateView):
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


class CategoryListView(OTPRequiredMixin, ListView):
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
        
class CategoryCreateView(OTPRequiredMixin, SuccessMessageMixin, CreateView):
    model = Category
    form_class = CategoryForm
    template_name = "dashboard/categories/form.html"
    success_url = reverse_lazy("dashboard:category_list")
    # super() = il contesto di base (view, ecc.); poi aggiungiamo i nostri dati
    success_message = 'Categoria "%(name)s" creata. '
    
    
class CategoryUpdateView(OTPRequiredMixin, SuccessMessageMixin, UpdateView):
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
    
class CategoryDeleteView(OTPRequiredMixin, DeleteView):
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
    
class ClientMarkReadView(OTPRequiredMixin, View):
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

class ProductListView(OTPRequiredMixin, ListView):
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

class ProductCreateView(OTPRequiredMixin,SuccessMessageMixin, CreateView):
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
             
        
            
class ProductUpdateView(OTPRequiredMixin,SuccessMessageMixin, UpdateView):
    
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
        
        
class ProductDeleteView(OTPRequiredMixin, DeleteView):
    model = Product
    success_url = reverse_lazy("dashboard:product_list")
    http_method_names = ["post"]
    
    def form_valid(self, form):
        
        name = self.object.name
        response = super().form_valid(form)
        # Immagine NON cancellata: il prodotto si può ripristinare con restore()
        messages.success(self.request, f"Prodotto «{name}» eliminato.")
        return response
    
class ProductDetailView(OTPRequiredMixin, DetailView):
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
    
class ClientListView(OTPRequiredMixin,ListView):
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
                Q(client_name__icontains=self.search) | Q(client_email__icontains=self.search) | Q(client_surname__icontains=self.search))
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


        
class ClientDetailView(OTPRequiredMixin, DetailView):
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


class ContactDashboardListView(OTPRequiredMixin,ListView):
    model = Contact
    template_name = "dashboard/contacts/list.html"
    context_object_name = "contacts"
    ordering = ["name"] 
    
class ContactCreateView(OTPRequiredMixin, SuccessMessageMixin, CreateView):
    model = Contact
    form_class = ContactForm
    template_name = "dashboard/contacts/form.html"
    success_url = reverse_lazy("dashboard:contact_list")
    success_message = 'Recapito "%(name)s" creato.'
    
class ContactUpdateView(OTPRequiredMixin,SuccessMessageMixin, UpdateView):
    model = Contact
    form_class = ContactForm
    template_name = "dashboard/contacts/form.html"
    success_url = reverse_lazy("dashboard:contact_list")
    success_message = 'Recapito "%(name)s" aggiornato.'
    
class ContactDeleteView(OTPRequiredMixin, DeleteView):
    model = Contact
    success_url = reverse_lazy("dashboard:contact_list")
    http_method_names  = ["post"]
    
    def form_valid(self, form):
        name = self.object.name
        response = super().form_valid(form)
        messages.success(self.request, f'Recapito "{name}" eliminato')
        return response
    
# ======== Utenti: solo il superuser ========


class UserListView(SuperuserRequiredMixin, ListView):
    queryset = get_user_model().objects.filter(is_superuser=False).order_by("username")
    template_name = "dashboard/users/list.html"
    context_object_name = "accounts"
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["max_users"] = settings.MAX_DASHBOARD_USERS
        # Serve solo a mostrare o nascondere il bottonoe: limite vero è nel form 
        context["can_add"] = len(context["accounts"]) < settings.MAX_DASHBOARD_USERS
        return context
    
class UserCreateView(SuperuserRequiredMixin, SuccessMessageMixin, CreateView):
    form_class = DashboardUserForm
    template_name = "dashboard/users/form.html"
    success_url = reverse_lazy("dashboard:user_list")
    success_message = 'Profilo "%(username)s" creato.'
    
class UserDeleteView(SuperuserRequiredMixin, DeleteView):
    queryset = get_user_model().objects.filter(is_superuser=False)
    success_url = reverse_lazy("dashboard:user_list")
    http_method_names = ["post"]
    
    def form_valid(self, form):
        # Salva il nome Prima di eliminare
        username = self.object.username
        response = super().form_valid(form)
        messages.success(self.request, f'Profilo "{username}" eliminato.')
        return response    
        
    



# ======== Profilo: dati personali + cambio password nella STESSA pagina ========

class ProfileUpdateView(OTPRequiredMixin, SuccessMessageMixin, UpdateView):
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


class ProfilePasswordView(OTPRequiredMixin, SuccessMessageMixin, PasswordChangeView):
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


# never_cache: QR e codici di riserva sono SEGRETI → il browser non deve salvarli in cache
# (altrimenti col tasto "indietro" qualcuno potrebbe rivederli)
@method_decorator(never_cache, name="dispatch")
class OTPSetupView(LoginRequiredMixin, View):
    template_name = "dashboard/otp_setup.html"
    
    def get_device(self):
        # Il dispositivo "in prova" dell'utente (confirmed=False finché non mette un codice giusto).
        # get_or_create: se ricarichi la pagina il segreto NON cambia → il QR già scansionato resta valido
        device, _= TOTPDevice.objects.get_or_create(
            user=self.request.user,
            confirmed=False,
            defaults={"name": "App di autenticazione"},
        )
        return device
    
    def get_context(self, device, form):
        # config_url = "otpauth://totp/Saponari Eventi:roberto?secret=...&issuer=..."
        # SvgPathImage → un unico <svg> come testo: niente file su disco, niente Pillow
        img = qrcode.make(device.config_url, image_factory=qrcode.image.svg.SvgPathImage)
        return {
            "form": form,
            # mark_safe: l'SVG lo generiamo NOI, quindi è sicuro inserirlo come HTML
            "qr_svg": mark_safe(img.to_string(encoding="unicode")),
            # stessa chiave del QR, in base32: per chi deve inserirla a mano nell'app
            "secret": b32encode(device.bin_key).decode(),
        }
        
    def create_backup_codes(self, user, count=10):
        # Un solo set di codici per Utente, i vecchi si cancellano e se ne creano di nuovi
        StaticDevice.objects.filter(user=user).delete()
        device = StaticDevice.objects.create(user=user, name="Codici di riserva", confirmed=True)
        codes = [StaticToken.random_token() for _ in range(count)]
        for code in codes:
             # token_set = related_name della ForeignKey di StaticToken verso StaticDevice
             device.token_set.create(token=code)
        return codes

    def get(self, request):
        # 2FA già attiva (esiste un dispositivo CONFERMATO) → niente nuovo QR
        if user_has_device(request.user):
            messages.info(request, "La verifica in due passaggi è già attiva.")
            return redirect("dashboard:profile")
        device = self.get_device()
        return render(request, self.template_name, self.get_context(device, OTPTokenForm()))
    
    def post(self, request):
        if user_has_device(request.user):
            return redirect("dashboard:profile")
        device = self.get_device()
        form = OTPTokenForm(request.POST)
        # "and" si ferma al primo False: verify_token parte solo se il form è valido (6 cifre)
        if form.is_valid() and device.verify_token(form.cleaned_data["token"]):
            device.confirmed = True
            device.save()
            backup_codes = self.create_backup_codes(request.user)
            # segna QUESTA sessione come verificata: request.user.is_verified() → True
            otp_login(request, device)
            return render(request, "dashboard/otp_backup_codes.html", {"backup_codes": backup_codes})
        
        # Form valido ma codice sbagliato/scaduto (dopo ogni errore django-otp allunga l'attesa)
        if form.is_valid():
            form.add_error("token", "Codice errato o scaduto. Riprova con quello nuovo.")
        return render(request, self.template_name, self.get_context(device, form))

@method_decorator(never_cache, name="dispatch")
class OTPVerifyView(LoginRequiredMixin, View):
    # registration/ come login.html: stessa pagina "da ospite", senza sidebar
    template_name = "registration/otp_verify.html"
    
    def get_next_url(self):
        # next arriva nell'URL (GET) o dal campo nascosto del form (POST)
        next_url = self.request.POST.get("next") or self.request.GET.get("next")
         # Solo indirizzi del NOSTRO sito: blocca ?next=https://sito-truffa.it (open redirect)
        if next_url and url_has_allowed_host_and_scheme(
            next_url,
            allowed_hosts={self.request.get_host()},
            require_https=self.request.is_secure(),
        ):
            return next_url
        # resolve_url trasforma il nome dell'url in indirizzo ("/dashboard/")
        return resolve_url("dashboard:home")
    
    def render_form(self, form):
        return render(self.request, self.template_name, {"form": form, "next": self.get_next_url()})
    
    def get(self, request):
        # Già verificato in questa sesione, niente da fare
        if request.user.is_verified():
            return redirect(self.get_next_url())
        #Nessun dispositivo confermato, prima va configurato 2FA
        if not user_has_device(request.user):
            return redirect("dashboard:otp_setup")
        return self.render_form(OTPVerifyForm())
    
    def post(self, request):
        if not user_has_device(request.user):
            return redirect("dashboard:otp_setup")
        form = OTPVerifyForm(request.POST)
        
        if form.is_valid():
            token = form.cleaned_data["token"]
            # Scegliamo il dispositivo giusto per il formato: cifre, app, lettere, codice di riserva
            model = TOTPDevice if token.isdigit() else StaticDevice
            device = model.objects.devices_for_user(request.user, confirmed=True).first()
            # verfify_token (django_otp) = controllo in transizione + limite di tentativi.
            # Restituisce il dispositivo se il codice è giusto, altrimenti None
            if device is not None:
                device = verify_token(request.user, device.persistent_id, token)
                
            if device is not None:
                # Da qui request.user.is_verified() = True per tutta la sessione
                otp_login(request, device)
                if isinstance(device, StaticDevice):
                    remaining = device.token_set.count()
                    messages.warning(
                        request,
                        f"Hai usato un codice di riserva, te ne restano {remaining}",
                    )
                return redirect(self.get_next_url())
            form.add_error("token", "Codice errato o scaduto. Riprova.")
            
        return self.render_form(form)