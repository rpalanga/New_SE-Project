from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Contact, Client
from .serializers import ContactSerializer, ClientSerializer
from rest_framework import status
from rest_framework.throttling import ScopedRateThrottle


class ContactListView(APIView):
    def get(self, request):
        contacts = Contact.objects.all()
        serializer = ContactSerializer(contacts, many=True)
        return Response({'success': True, 'results':serializer.data})

class ClientCreateView(APIView):
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'clients'
    def post(self, request):
        serializer = ClientSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({'success': True, 'message':'Richiesta di contatto inviata correttamente'}, status=status.HTTP_201_CREATED)
        return Response({'success':False, 'errors':serializer.errors}, status=status.HTTP_400_BAD_REQUEST)