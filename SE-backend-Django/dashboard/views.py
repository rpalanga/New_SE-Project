from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count
from django.views.generic import TemplateView

from catalog.models import Category, Product
from contacts.models import Client

#ricorda che LoginRequired va prima perchè deve controllare se l'user è loggato
class HomeView(LoginRequiredMixin, TemplateView):
    template_name = "dashboard/home.html"
    
    def get_context_data(self, **kwargs):
        
        context = super().get_context_data(**kwargs)
        
        context['products_count'] = Product.objects.count()
        context['categories_count'] = Category.objects.count()
        context['clients_count'] = Client.objects.count()
        #Le ultime 10 richieste collegando gli items ai clients riordinandoli dal più recente
        context['latest_clients'] = (
            Client.objects
            .annotate(items_count=Count("items"))
            .prefetch_related("items__product")
            .order_by("-created_at")[:10]
        )
        return context
        
        


