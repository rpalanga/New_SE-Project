from django.core.management.base import BaseCommand
from django.db import transaction

from catalog.models import Category, Product
from contacts.models import Contact, Client

CATEGORIES = [("Sedie", "SE"),
              ("Tavoli", "TA"),
              ("Tavoli Curvi", "TC"),
              ("Attrezzature", "AT"),
              ("Gazzebi", "GA"), 
              ("Vettovaglie", "VE"),
              ]

PRODUCTS = [
    {
        "name": "Product 1",
        "description": "Description for Product 1 sedie",
        "available": True,
        "category": "Sedie",
    },
    {
        "name": "Product 2",
        "description": "Description for Product 2 sedie",
        "available": True,
        "category": "Sedie",
    },
    {
        "name": "Product 1",
        "description": "Description for Product 1 Tavoli",
        "available": False,
        "category": "Tavoli",
    },
    {
        "name": "Product 1",
        "description": "Description for Product 1 Tavoli Curvi",
        "available": False,
        "category": "Tavoli Curvi",
    },
    {
        "name": "Product 1",
        "description": "Description for Product 1 Attrezzature",
        "available": True,
        "category": "Attrezzature",
    },
    {
        "name": "Product 1",
        "description": "Description for Product 1 Gazzebi",
        "available": False,
        "category": "Gazzebi",
    },
    {
        "name": "Product 1",
        "description": "Description for Product 1 Vettovaglie",
        "available": True,
        "category": "Vettovaglie",
    },
]

CONTACTS = [
    {
        "name": "Davide",
        "email": "davide.bello@libero.it",
        "cell": "3456789123",
        "address": "via Modello 1",
    },
    {
        "name": "Peter",
        "email": "peter.bello@libero.it",
        "cell": "3456789124",
        "address": "via Modello 2",
    },
]

CLIENTS = [
    {
        "client_name": "John Doe",
        "client_email": "john.doe@example.com",
        "client_cell": "+1234567890",
        "client_address": "123 Maple Street, Springfield, USA",
        "message": "Looking forward to discussing the project.",
    },
    {
        "client_name": "Jane Smith",
        "client_email": "jane.smith@example.com",
        "client_cell": "+9876543210",
        "client_address": "456 Elm Street, Metropolis, USA",
        "message": "Please provide an update on the proposal.",
    },
    {
        "client_name": "Michael Johnson",
        "client_email": "michael.johnson@example.com",
        "client_cell": "+1122334455",
        "client_address": "789 Oak Avenue, Gotham City, USA",
        "message": "Can we schedule a meeting next week?",
    },
    {
        "client_name": "Emily Davis",
        "client_email": "emily.davis@example.com",
        "client_cell": "+2233445566",
        "client_address": "101 Pine Street, Star City, USA",
        "message": "Thank you for the quick response.",
    },
    {
        "client_name": "Chris Wilson",
        "client_email": "chris.wilson@example.com",
        "client_cell": "+3344556677",
        "client_address": "202 Cedar Drive, Central City, USA",
        "message": "Please send over the final contract.",
    },
]

class Command(BaseCommand):
    help = 'Popola il database con i dati di esempio'
    
    def add_arguments(self, parser):
        parser.add_argument('--reset', action='store_true', help = 'Svuota le tabelle prima di popolarle')
        
    @transaction.atomic
    def handle(self, *args, **options):
        if options['reset']:
            Product.all_objects.all().delete()
            Category.objects.all().delete()
            Contact.objects.all().delete()
            Client.objects.all().delete()
            self.stdout.write('Tabelle Svuotate')
            
        categories = {}
        for name,code in CATEGORIES:
            categories[name] = Category.objects.create(
                name=name,
                code=code
                )
            
            
        for data in PRODUCTS:
            Product.objects.create(
                name=data['name'],
                description=data['description'],
                available=data['available'],
                category=categories[data['category']],
            )
        
        for data in CONTACTS:
            Contact.objects.create(**data)
            
        for data in CLIENTS:
            Client.objects.create(**data)
            
        self.stdout.write(self.style.SUCCESS(
            f'Creati: {Category.objects.count()} categorie, '
            f'{Product.objects.count()} prodotti, '
            f'{Contact.objects.count()} contatti, '
            f'{Client.objects.count()} richieste clienti'
        ))
            
