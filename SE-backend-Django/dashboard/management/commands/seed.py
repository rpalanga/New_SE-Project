from django.core.management.base import BaseCommand
from django.db import transaction

from catalog.models import Category, Product
from contacts.models import Contact, Client

CATEGORIES = [("Sedie", "SE"),
              ("Tavoli", "TA"),
              ("Tavoli Curvi", "TC"),
              ("Attrezzature", "AT"),
              ("Arredi", "AR"), 
              ("Minuterie", "MI"),
              ]

PRODUCTS = [
    # --- Sedie ---
    {"name": "Sedia Croce", "description": "Sedia in legno con schienale a croce.", "available": True, "category": "Sedie"},
    {"name": "Sedia Thonet", "description": "Sedia Thonet in legno curvato.", "available": True, "category": "Sedie"},
    {"name": "Sedia Mhonet", "description": "Sedia Thonet.", "available": True, "category": "Sedie"}, 
    {"name": "Sedia Thonet Nera", "description": "Sedia Thonet in legno curvato, colore nero.", "available": True, "category": "Sedie"},
    {"name": "Sedia Ghost", "description": "Sedia trasparente in policarbonato.", "available": True, "category": "Sedie"},
    {"name": "Sedia Folder", "description": "Sedia pieghevole.", "available": True, "category": "Sedie"},
    {"name": "Sedia Chiavarina", "description": "Sedia Chiavarina classica.", "available": True, "category": "Sedie"},
    {"name": "Sedia Chiavarina Oro", "description": "Sedia Chiavarina, finitura oro.", "available": True, "category": "Sedie"},
    {"name": "Sedia Chiavarina Nera", "description": "Sedia Chiavarina, finitura nera.", "available": True, "category": "Sedie"},
    {"name": "Sedia City", "description": "Sedia City.", "available": True, "category": "Sedie"},
    {"name": "Sedia Goya", "description": "Sedia Goya.", "available": True, "category": "Sedie"},
    {"name": "Sedia Provenza", "description": "Sedia Provenza.", "available": True, "category": "Sedie"},
    {"name": "Puof Cilindro Nero", "description": "Pouf cilindrico, colore nero.", "available": True, "category": "Sedie"},
    {"name": "Puof Cilindro Bianco", "description": "Pouf cilindrico, colore bianco.", "available": True, "category": "Sedie"},
    {"name": "Puof Cubo", "description": "Pouf a forma di cubo.", "available": True, "category": "Sedie"},

    # --- Tavoli ---
    {"name": "Tavolo Tecnico Rettangolare", "description": "Tavolo tecnico rettangolare per banchetti.", "available": True, "category": "Tavoli"},
    {"name": "Tavolo Tondo", "description": "Tavolo tondo per banchetti.", "available": True, "category": "Tavoli"},
    {"name": "Tavolo Shabby Brown", "description": "Tavolo in legno stile shabby, colore marrone.", "available": True, "category": "Tavoli"},
    {"name": "Tavolo Shabby Brown con cavalletti", "description": "Tavolo in legno stile shabby su cavalletti.", "available": True, "category": "Tavoli"},
    {"name": "Tavolo Alto Tondo 80 cm", "description": "Tavolo alto tondo, diametro 80 cm.", "available": True, "category": "Tavoli"},

    # --- Tavoli Curvi ---
    {"name": "Tavolo Curvo Composizione S", "description": "Tavoli curvi in composizione a S.", "available": True, "category": "Tavoli Curvi"},
    {"name": "Tavolo Curvo Circolare 12 m", "description": "Tavoli curvi in composizione circolare, diametro 12 metri.", "available": True, "category": "Tavoli Curvi"},
    {"name": "Tavolo Curvo Circolare 8 m", "description": "Tavoli curvi in composizione circolare, diametro 8 metri.", "available": True, "category": "Tavoli Curvi"},

    # --- Arredi ---
    {"name": "Set Folder", "description": "Set di arredi Folder.", "available": True, "category": "Arredi"},
    {"name": "Set Ferro Battuto", "description": "Set di arredi in ferro battuto.", "available": True, "category": "Arredi"},
    {"name": "Set Vera", "description": "Set di arredi Vera.", "available": True, "category": "Arredi"},
    {"name": "Set Country", "description": "Set di arredi stile country.", "available": True, "category": "Arredi"},
    {"name": "Set Luigi XVI", "description": "Set di arredi stile Luigi XVI.", "available": True, "category": "Arredi"},
    {"name": "Panca da Cerimonia", "description": "Panca per cerimonie.", "available": True, "category": "Arredi"},
    {"name": "Bancarella Buffet", "description": "Bancarella per allestimento buffet.", "available": True, "category": "Arredi"},
    {"name": "Stufa a Piramide", "description": "Stufa a piramide per esterni.", "available": True, "category": "Arredi"},
    {"name": "Braciere Rame", "description": "Braciere in rame.", "available": True, "category": "Arredi"},

    # --- Minuterie ---
    {"name": "Vassoi", "description": "Vassoi per servizio.", "available": True, "category": "Minuterie"},
    {"name": "Coppe Champagne", "description": "Coppe da champagne.", "available": True, "category": "Minuterie"},
    {"name": "Cilindri", "description": "Cilindri decorativi.", "available": True, "category": "Minuterie"},
    {"name": "Pumi", "description": "Pumi decorativi.", "available": True, "category": "Minuterie"},
    {"name": "Tableau Mariage", "description": "Tableau per la disposizione degli invitati.", "available": True, "category": "Minuterie"},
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
            
