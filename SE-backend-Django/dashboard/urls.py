from django.urls import path
from . import views

app_name = "dashboard"

urlpatterns = [
    path("", views.HomeView.as_view(), name="home"),
    path("categorie/", views.CategoryListView.as_view(), name="category_list"),
    
    #path per le nuove categorie con il form vuoto
    path("categorie/nuova/", views.CategoryCreateView.as_view(), name="category_create"),
    #<int:pk> = numero dell'url passato alla vista (es. /categoria/43/modifica/)
    path("categorie/<int:pk>/modifica/", views.CategoryUpdateView.as_view(), name="category_update"),
    # Solo POST (vedi http_method_names): ci arriva il form della modale di conferma
    path("categorie/<int:pk>/elimina/", views.CategoryDeleteView.as_view(), name="category_delete"),
    # Solo POST (fetch dalla home): segna come letta la richiesta con questa pk
    path("richieste/<int:pk>/letta/", views.ClientMarkReadView.as_view(), name="client_mark_read"),
    # Prodotti
    path("prodotti/", views.ProductListView.as_view(), name="product_list"),
    path("prodotti/<int:pk>/", views.ProductDetailView.as_view(), name="product_detail"),
    path("prodotti/nuovo/", views.ProductCreateView.as_view(), name="product_create"),
    path("prodotti/<int:pk>/modifica/", views.ProductUpdateView.as_view(), name="product_update"),
    path("prodotti/<int:pk>/elimina/", views.ProductDeleteView.as_view(), name="product_delete"),
    
    #Per i Clienti
    path("richieste/", views.ClientListView.as_view(), name="client_list"),
    path("richieste/<int:pk>/", views.ClientDetailView.as_view(), name="client_detail"),
    
        # Recapiti
    path("recapiti/", views.ContactDashboardListView.as_view(), name="contact_list"),
    path("recapiti/nuovo/", views.ContactCreateView.as_view(), name="contact_create"),
    path("recapiti/<int:pk>/modifica/", views.ContactUpdateView.as_view(), name="contact_update"),
    path("recapiti/<int:pk>/elimina/", views.ContactDeleteView.as_view(), name="contact_delete"),
    
        # Profilo: GET/POST dati personali; solo POST per la password
    path("profilo/", views.ProfileUpdateView.as_view(), name="profile"),
    path("profilo/password/", views.ProfilePasswordView.as_view(), name="profile_password"),
    # 2FA: configurazione dell'app di autenticazione (QR + primo codice + codici di riserva)
    path("profilo/2fa/", views.OTPSetupView.as_view(), name="otp_setup"),
    # 2FA: secondo passaggio del login (codice dell'app o codice di riserva)
    path("verifica/", views.OTPVerifyView.as_view(), name="otp_verify"),
    
        # Utenti: solo superuser
    path("utenti/", views.UserListView.as_view(), name="user_list"),
    path("utenti/nuovo/", views.UserCreateView.as_view(), name="user_create"),
    path("utenti/<int:pk>/elimina/", views.UserDeleteView.as_view(), name="user_delete"),
]
