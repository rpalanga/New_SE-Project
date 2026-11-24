from datetime import timedelta

from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count
from django.utils import timezone

from django.views.generic import TemplateView

from catalog.models import Category, Product
from contacts.models import Client

NEW_REQUEST_DAYS = 7

#ricorda che LoginRequired va prima perchè deve controllare se l'user è loggato

class HomeView(LoginRequiredMixin, TemplateView):
    template_name = "dashboard/home.html"
    
    def get_context_data(self, **kwargs):
        
        context = super().get_context_data(**kwargs)
        
        context['products_count'] = Product.objects.count()
        context['categories_count'] = Category.objects.count()
        # since = il momento di 7 giorni fa (adesso meno la durata)
        since = timezone.now() - timedelta(days=NEW_REQUEST_DAYS)
        
        # __gte = "maggiore o uguale": richieste arrivate da "since" in poi → 1 query COUNT
        context['new_clients_count'] = Client.objects.filter(created_at__gte=since).count()
        
        # passiamo il numeo dei giorni così non bisogna sengarlo a mano
        context['new_request_days'] = NEW_REQUEST_DAYS
        
        
        
        #Le ultime 10 richieste collegando gli items ai clients riordinandoli dal più recente
        context['latest_clients'] = (
            Client.objects
            .annotate(items_count=Count("items"))
            .prefetch_related("items__product")
            .order_by("-created_at")[:10]
        )
        return context
        
        


