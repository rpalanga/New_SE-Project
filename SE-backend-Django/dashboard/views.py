from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView

#ricorda che LoginRequired va prima perchè deve controllare se l'user è loggato
class HomeView(LoginRequiredMixin, TemplateView):
    template_name = "dashboard/home.html"


