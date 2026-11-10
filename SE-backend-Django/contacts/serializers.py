from rest_framework import serializers
from .models import Client,Contact

class ContactSerializer(serializers.ModelSerializer):
    class Meta:
        model = Contact
        fields = ['id', 'name', 'email', 'cell', 'address', 'created_at', 'updated_at']
        
class ClientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Client
        fields = ['id', 'client_name', 'client_email', 'client_cell', 'client_address', 'message', 'created_at', 'updated_at']