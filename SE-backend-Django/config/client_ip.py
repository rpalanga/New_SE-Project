from rest_framework.throttling import BaseThrottle


# Dietro Caddy, REMOTE_ADDR è l'IP di Caddy: uguale per tutti.
# DRF ricava già quello del visitatore con NUM_PROXIES, quindi lo riuso.
def get_client_ip(request):
    return BaseThrottle().get_ident(request)