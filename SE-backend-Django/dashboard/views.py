from datetime import timedelta

from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.shortcuts import redirect
from django.db.models import Count, Q
from django.utils import timezone

from django.urls import reverse_lazy 

from django.views.generic import TemplateView, ListView, CreateView, UpdateView, DeleteView

from .forms import CategoryForm 

from catalog.models import Category, Product
from contacts.models import Client

from django.contrib.messages.views import SuccessMessageMixin


NEW_REQUEST_DAYS = 7

# ricorda che LoginRequired va prima perchè deve controllare se l'user è loggato


class HomeView(LoginRequiredMixin, TemplateView):
    template_name = "dashboard/home.html"

    def get_context_data(self, **kwargs):
        # super() = il contesto di base (view, ecc.); poi aggiungiamo i nostri dati
        context = super().get_context_data(**kwargs)

        context["products_count"] = Product.objects.count()
        context["categories_count"] = Category.objects.count()
        # since = il momento di 7 giorni fa (adesso meno la durata)
        since = timezone.now() - timedelta(days=NEW_REQUEST_DAYS)

        # __gte = "maggiore o uguale": richieste arrivate da "since" in poi → 1 query COUNT
        context["new_clients_count"] = Client.objects.filter(
            created_at__gte=since
        ).count()

        # passiamo il numeo dei giorni così non bisogna sengarlo a mano
        context["new_request_days"] = NEW_REQUEST_DAYS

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
    
        
    
            
        
    
