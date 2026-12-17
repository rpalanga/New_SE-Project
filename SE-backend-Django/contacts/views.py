import logging
from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Contact, Client
from .serializers import ContactSerializer, ClientSerializer
from rest_framework import status
from rest_framework.throttling import ScopedRateThrottle
from django.core.mail import EmailMessage
from django.conf import settings

logger = logging.getLogger(__name__)

class ContactListView(APIView):
    def get(self, request):
        contacts = Contact.objects.all()
        serializer = ContactSerializer(contacts, many=True)
        return Response({'success': True, 'results':serializer.data})

class ClientCreateView(APIView):
    authentication_classes = []
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'clients'
    def post(self, request):
        serializer = ClientSerializer(data=request.data)
        if serializer.is_valid():
            client = serializer.save()
            items = client.items.select_related('product')
            
            if items:
                elenco_items = "\n".join(
                    f"- {item.product.code} {item.product.name} x {item.quantity}"
                    for item in items
                )
            else:
                elenco_items = "Non è stato indicato nessun prodotto "
                
            email = EmailMessage(
                subject= f"Nuova Richiesta: {client.client_name} {client.client_surname}",
                body = (
                    f"Nome: {client.client_name}\n"
                    f"Cognome: {client.client_surname}\n"
                    f"Email: {client.client_email}\n"
                    f"Numero di Telefono: {client.client_cell or 'non indicato'}\n"
                    f"Data Evento: {client.event_date:%d/%m/%Y}\n"
                    f"Messaggio: {client.message}\n"
                    f"\nProdotti richiesti:\n{elenco_items}\n"
                ),
                to=settings.ADMIN_EMAIL,
                reply_to=[client.client_email],
            )
            try:
                email.send()
            except Exception:
                logger.exception("Invio email per la richiesta cliente %s fallito", client.pk)
            
            return Response({'success': True, 'message':'Richiesta di contatto inviata correttamente'}, status=status.HTTP_201_CREATED)
        
        return Response({'success':False, 'errors':serializer.errors}, status=status.HTTP_400_BAD_REQUEST)