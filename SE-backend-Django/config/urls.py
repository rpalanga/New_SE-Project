"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django_otp.admin import OTPAdminSite
from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import path,include
from django.views.generic import RedirectView
from django.conf.urls.static import static
from django.conf import settings

 # 2FA anche per /admin/: cambiamo la CLASSE dell'admin già esistente.
# Così restano tutti i modelli registrati con @admin.register e il nome "admin" degli URL,
# ma has_permission() pretende in più request.user.is_verified().
admin.site.__class__ = OTPAdminSite


urlpatterns = [
   
    # permanent=False → redirect 302 (temporaneo): il browser non lo memorizza
    path('', RedirectView.as_view(pattern_name='login', permanent=False)),
    # LoginView usa di default il template "registration/login.html".
    path('login/', auth_views.LoginView.as_view(redirect_authenticated_user=True), name='login'),
    
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    
    
    path('admin/', admin.site.urls),
    path('api/', include('catalog.urls')),
    path('api/', include('contacts.urls')),
    path('dashboard/', include('dashboard.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)


    


