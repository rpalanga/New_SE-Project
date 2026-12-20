from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import redirect_to_login
from django.shortcuts import redirect
from django.core.exceptions import PermissionDenied

from django_otp import user_has_device

class OTPRequiredMixin(LoginRequiredMixin):         
    """
    Come LoginRequiredMixin, ma in più pretende la 2FA:
    password (autenticato) + codice in questa sessione (verificato).
    """
    
    
    
    def dispatch(self, request, *args, **kwargs):
        # 1) Non loggato → stesso comportamento di LoginRequiredMixin (redirect al login con ?next=)
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        # 2) Loggato con la sola password, codice non ancora inserito in questa sessione
        if not request.user.is_verified():
            if user_has_device(request.user):
                # Ha l'app configurata → pagina del codice.
                # redirect_to_login aggiunge ?next=<pagina richiesta>, così dopo il codice ci torna
                return redirect_to_login(request.get_full_path(), "dashboard:otp_verify")
            # Nessun dispositivo → la 2FA va configurata prima di usare la dashboard
            return redirect("dashboard:otp_setup")
        # 3) Verificato → super() = LoginRequiredMixin.dispatch → poi get/post della vista
        return super().dispatch(request, *args, **kwargs)
    
    
class SuperuserRequiredMixin(OTPRequiredMixin):
    """ Come OTPRequiredMixin, ma in più pretende il superuser."""
    
    def dispatch(self, request, *args, **kwargs):
        # Ha superato password e codice, ma non è superuser
        if request.user.is_verified() and not request.user.is_superuser:
            raise PermissionDenied
        #tutti gli altri casi li gestisce già OTPRequiredMixin
        return super().dispatch(request, *args, **kwargs)