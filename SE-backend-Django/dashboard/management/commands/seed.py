from datetime import date, timedelta

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from catalog.models import Category, Product
from contacts.models import Contact, Client, ClientItem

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
        "client_name": "Giulia Bianchi",
        "client_email": "giulia.bianchi@example.com",
        "client_cell": "3331234567",
        "event_date": date(2027, 6, 12),
        "message": "Buongiorno, ci sposiamo a giugno.\nVorremmo sedie chiavarine e tavoli tondi per 120 invitati.",
        "items": [("Sedia Chiavarina Oro", 120), ("Tavolo Tondo", 12), ("Tableau Mariage", 1)],
        "days_ago": 1,
    },
    {
        "client_name": "Marco Esposito",
        "client_email": "marco.esposito@example.com",
        "client_cell": "",
        "event_date": date(2027, 3, 20),
        "message": "Salve, per una cena aziendale all'aperto servono anche delle stufe. È possibile la consegna?",
        "items": [("Tavolo Tecnico Rettangolare", 8), ("Sedia Folder", 60), ("Stufa a Piramide", 4)],
        "days_ago": 3,
    },
    {
        "client_name": "Anna Russo",
        "client_email": "anna.russo@example.com",
        "client_cell": "3479876543",
        "event_date": date(2027, 5, 8),
        "message": "Vorrei un preventivo per un set country per la festa di compleanno di mia figlia.",
        "items": [("Set Country", 2)],
        "days_ago": 6,
    },
    {
        "client_name": "Luca Verdi",
        "client_email": "luca.verdi@example.com",
        "client_cell": "3201122334",
        "event_date": date(2027, 2, 14),
        "message": "Mi servono informazioni sui tavoli curvi per un evento a San Valentino.",
        "items": [("Tavolo Curvo Composizione S", 1), ("Sedia Ghost", 30)],
        "days_ago": 10,   # più vecchia di 7 giorni → NON conta tra le nuove
    },
    {
        "client_name": "Sara Colombo",
        "client_email": "sara.colombo@example.com",
        "client_cell": "",
        "event_date": date(2027, 1, 16),
        "message": "Avete disponibilità di coppe champagne per un brindisi di 80 persone?",
        "items": [("Coppe Champagne", 80), ("Vassoi", 6), ("Tavolo Alto Tondo 80 cm", 5)],
        "days_ago": 20,
    },
    {
        "client_name": "Paolo Gallo",
        "client_email": "paolo.gallo@example.com",
        "client_cell": "3395566778",
        "event_date": date(2027, 4, 2),
        "message": "Solo una domanda: fate anche il montaggio?",
        "items": [],      # richiesta senza prodotti: deve funzionare anche così
        "days_ago": 30,
    },
]

class Command(BaseCommand):
    help = 'Popola il database con i dati di esempio'
    
    def add_arguments(self, parser):
        parser.add_argument('--reset', action='store_true', help = 'Svuota le tabelle prima di popolarle')
        
    @transaction.atomic
    def handle(self, *args, **options):
        if options['reset']:
            Client.objects.all().delete()
            Product.all_objects.all().delete()
            Category.objects.all().delete()
            Contact.objects.all().delete()
            self.stdout.write('Tabelle Svuotate')
            
        categories = {}
        for name,code in CATEGORIES:
            categories[name] = Category.objects.create(
                name=name,
                code=code
                )
            
        products = {}    
        for data in PRODUCTS:
            products[data['name']] = Product.objects.create(
                name=data['name'],
                description=data['description'],
                available=data['available'],
                category=categories[data['category']],
            )
        
        for data in CONTACTS:
            Contact.objects.create(**data)
            
        now = timezone.now()   
        for data in CLIENTS:
            data = dict(data)
            items = data.pop('items')
            days_ago = data.pop('days_ago')
            
            client = Client.objects.create(**data)
            
            Client.objects.filter(pk=client.pk).update(created_at=now - timedelta(days=days_ago))
            
            for product_name,quantity in items:
                ClientItem.objects.create(
                    client=client,
                    product=products[product_name],
                    quantity=quantity,
                )
            
        self.stdout.write(self.style.SUCCESS(
            f'Creati: {Category.objects.count()} categorie, '
            f'{Product.objects.count()} prodotti, '
            f'{Contact.objects.count()} contatti, '
            f'{Client.objects.count()} richieste clienti, '
            f'{ClientItem.objects.count()} righe prodotto'
        ))
            
