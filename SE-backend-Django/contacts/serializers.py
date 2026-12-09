from rest_framework import serializers
from .models import Client, Contact, ClientItem
from django.core.validators import RegexValidator
from django.utils import timezone
from django.db import transaction

cell_validator = RegexValidator(
    regex=r"^\+?[0-9\s\-]+$",
    message="Il cellulare può contenere solo numeri, spazi, trattini e un + iniziale",
    code="invalid_cell",
)


class ContactSerializer(serializers.ModelSerializer):
    class Meta:
        model = Contact
        fields = ["id", "name", "email", "cell", "address", "created_at", "updated_at"]
        extra_kwargs = {"cell": {"validators": [cell_validator]}}


class ClientItemSerializer(serializers.ModelSerializer):

    class Meta:
        model = ClientItem
        fields = ["product", "quantity"]


class ClientSerializer(serializers.ModelSerializer):
    website = serializers.CharField(required=False, allow_blank=True, write_only=True)
    items = ClientItemSerializer(many=True, required=False)

    class Meta:
        model = Client
        fields = [
            "id",
            "client_name",
            "client_surname",
            "client_email",
            "client_cell",
            "event_date",
            "message",
            "created_at",
            "updated_at",
            "website",
            "items",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]
        extra_kwargs = {"client_cell": {"validators": [cell_validator]}}

    def validate_event_date(self, value):
        today = timezone.localdate()
        if value < today:
            raise serializers.ValidationError(
                "Data dell'evento non può essere nel passato"
            )
        return value

    def validate_website(self, value):
        if value:
            raise serializers.ValidationError("Dati non validi")
        return value
    
    def validate_items(self, value):
        products = [item['product'] for item in value]
        
        if len(products) != len(set(products)):
            raise serializers.ValidationError(
                "Lo stesso prodotto è presente più di una volta"
            )
        return value

    def create(self, validated_data):
        validated_data.pop("website", None)
        items = validated_data.pop("items", [])

        with transaction.atomic():
            client = super().create(validated_data)
            for item in items:
                ClientItem.objects.create(client=client, **item)

        return client
