from datetime import date, timedelta

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from catalog.models import Category, Product
from contacts.models import Contact, Client, ClientItem

CATEGORIES = [
    {
        "name": "Sedie",
        "code": "SE",
        "name_en": "Chairs",
        "description": "Sedie e pouf per ricevimenti, cerimonie e cene di gala: "
                       "dalla Chiavarina classica alla Ghost trasparente.",
        "description_en": "Chairs and poufs for receptions, ceremonies and gala dinners: "
                          "from the classic Chiavari to the clear Ghost chair.",
    },
    {
        "name": "Tavoli",
        "code": "TA",
        "name_en": "Tables",
        "description": "Tavoli rettangolari, tondi e alti per banchetti e aperitivi, "
                       "anche in legno stile shabby.",
        "description_en": "Rectangular, round and high tables for banquets and cocktails, "
                          "including shabby-style wooden tables.",
    },
    {
        "name": "Tavoli Curvi",
        "code": "TC",
        "name_en": "Curved Tables",
        "description": "Tavoli curvi componibili per allestimenti scenografici: "
                       "cerchi completi e composizioni a S.",
        "description_en": "Modular curved tables for striking layouts: "
                          "full circles and S-shaped compositions.",
    },
    {
        "name": "Attrezzature",
        "code": "AT",
        "name_en": "Equipment",
        "description": "Attrezzature tecniche per l'allestimento e la gestione dell'evento.",
        "description_en": "Technical equipment for setting up and running your event.",
    },
    {
        "name": "Arredi",
        "code": "AR",
        "name_en": "Furniture",
        "description": "Set di arredi, panche, buffet e complementi per creare "
                       "l'atmosfera giusta, dallo stile country al Luigi XVI.",
        "description_en": "Furniture sets, benches, buffet stalls and accents to create "
                          "the right atmosphere, from country style to Louis XVI.",
    },
    {
        "name": "Minuterie",
        "code": "MI",
        "name_en": "Accessories",
        "description": "Piccoli accessori che completano la tavola: "
                       "vassoi, coppe da champagne, cilindri e tableau mariage.",
        "description_en": "Small accessories to complete the table: "
                          "trays, champagne coupes, cylinders and seating charts.",
    },
]

# name_en / description_en = traduzioni inglesi di nome e descrizione
PRODUCTS = [
    # --- Sedie ---
    {"name": "Sedia Croce", "name_en": "Cross-back Chair", "description": "Sedia in legno con schienale a croce.", "description_en": "Wooden chair with a cross-shaped back.", "available": True, "category": "Sedie"},
    {"name": "Sedia Thonet", "name_en": "Thonet Chair", "description": "Sedia Thonet in legno curvato.", "description_en": "Thonet chair in bentwood.", "available": True, "category": "Sedie"},
    {"name": "Sedia Mhonet", "name_en": "Mhonet Chair", "description": "Sedia Thonet.", "description_en": "Thonet chair.", "available": True, "category": "Sedie"},
    {"name": "Sedia Thonet Nera", "name_en": "Black Thonet Chair", "description": "Sedia Thonet in legno curvato, colore nero.", "description_en": "Thonet chair in bentwood, black.", "available": True, "category": "Sedie"},
    {"name": "Sedia Ghost", "name_en": "Ghost Chair", "description": "Sedia trasparente in policarbonato.", "description_en": "Clear polycarbonate chair.", "available": True, "category": "Sedie"},
    {"name": "Sedia Folder", "name_en": "Folder Chair", "description": "Sedia pieghevole.", "description_en": "Folding chair.", "available": True, "category": "Sedie"},
    {"name": "Sedia Chiavarina", "name_en": "Chiavari Chair", "description": "Sedia Chiavarina classica.", "description_en": "Classic Chiavari chair.", "available": True, "category": "Sedie"},
    {"name": "Sedia Chiavarina Oro", "name_en": "Gold Chiavari Chair", "description": "Sedia Chiavarina, finitura oro.", "description_en": "Chiavari chair, gold finish.", "available": True, "category": "Sedie"},
    {"name": "Sedia Chiavarina Nera", "name_en": "Black Chiavari Chair", "description": "Sedia Chiavarina, finitura nera.", "description_en": "Chiavari chair, black finish.", "available": True, "category": "Sedie"},
    {"name": "Sedia City", "name_en": "City Chair", "description": "Sedia City.", "description_en": "City chair.", "available": True, "category": "Sedie"},
    {"name": "Sedia Goya", "name_en": "Goya Chair", "description": "Sedia Goya.", "description_en": "Goya chair.", "available": True, "category": "Sedie"},
    {"name": "Sedia Provenza", "name_en": "Provence Chair", "description": "Sedia Provenza.", "description_en": "Provence-style chair.", "available": True, "category": "Sedie"},
    {"name": "Puof Cilindro Nero", "name_en": "Black Cylinder Pouf", "description": "Pouf cilindrico, colore nero.", "description_en": "Cylindrical pouf, black.", "available": True, "category": "Sedie"},
    {"name": "Puof Cilindro Bianco", "name_en": "White Cylinder Pouf", "description": "Pouf cilindrico, colore bianco.", "description_en": "Cylindrical pouf, white.", "available": True, "category": "Sedie"},
    {"name": "Puof Cubo", "name_en": "Cube Pouf", "description": "Pouf a forma di cubo.", "description_en": "Cube-shaped pouf.", "available": True, "category": "Sedie"},

    # --- Tavoli ---
    {"name": "Tavolo Tecnico Rettangolare", "name_en": "Rectangular Banquet Table", "description": "Tavolo tecnico rettangolare per banchetti.", "description_en": "Rectangular folding table for banquets.", "available": True, "category": "Tavoli"},
    {"name": "Tavolo Tondo", "name_en": "Round Table", "description": "Tavolo tondo per banchetti.", "description_en": "Round banquet table.", "available": True, "category": "Tavoli"},
    {"name": "Tavolo Shabby Brown", "name_en": "Shabby Brown Table", "description": "Tavolo in legno stile shabby, colore marrone.", "description_en": "Shabby-style wooden table, brown.", "available": True, "category": "Tavoli"},
    {"name": "Tavolo Shabby Brown con cavalletti", "name_en": "Shabby Brown Trestle Table", "description": "Tavolo in legno stile shabby su cavalletti.", "description_en": "Shabby-style wooden table on trestles.", "available": True, "category": "Tavoli"},
    {"name": "Tavolo Alto Tondo 80 cm", "name_en": "Round Cocktail Table 80 cm", "description": "Tavolo alto tondo, diametro 80 cm.", "description_en": "Round high table, 80 cm diameter.", "available": True, "category": "Tavoli"},

    # --- Tavoli Curvi ---
    {"name": "Tavolo Curvo Composizione S", "name_en": "S-shaped Curved Table", "description": "Tavoli curvi in composizione a S.", "description_en": "Curved tables arranged in an S shape.", "available": True, "category": "Tavoli Curvi"},
    {"name": "Tavolo Curvo Circolare 12 m", "name_en": "Circular Curved Table 12 m", "description": "Tavoli curvi in composizione circolare, diametro 12 metri.", "description_en": "Curved tables arranged in a circle, 12 metre diameter.", "available": True, "category": "Tavoli Curvi"},
    {"name": "Tavolo Curvo Circolare 8 m", "name_en": "Circular Curved Table 8 m", "description": "Tavoli curvi in composizione circolare, diametro 8 metri.", "description_en": "Curved tables arranged in a circle, 8 metre diameter.", "available": True, "category": "Tavoli Curvi"},

    # --- Arredi ---
    {"name": "Set Folder", "name_en": "Folder Set", "description": "Set di arredi Folder.", "description_en": "Folder furniture set.", "available": True, "category": "Arredi"},
    {"name": "Set Ferro Battuto", "name_en": "Wrought Iron Set", "description": "Set di arredi in ferro battuto.", "description_en": "Wrought iron furniture set.", "available": True, "category": "Arredi"},
    {"name": "Set Vera", "name_en": "Vera Set", "description": "Set di arredi Vera.", "description_en": "Vera furniture set.", "available": True, "category": "Arredi"},
    {"name": "Set Country", "name_en": "Country Set", "description": "Set di arredi stile country.", "description_en": "Country-style furniture set.", "available": True, "category": "Arredi"},
    {"name": "Set Luigi XVI", "name_en": "Louis XVI Set", "description": "Set di arredi stile Luigi XVI.", "description_en": "Louis XVI-style furniture set.", "available": True, "category": "Arredi"},
    {"name": "Panca da Cerimonia", "name_en": "Ceremony Bench", "description": "Panca per cerimonie.", "description_en": "Bench for ceremonies.", "available": True, "category": "Arredi"},
    {"name": "Bancarella Buffet", "name_en": "Buffet Cart", "description": "Bancarella per allestimento buffet.", "description_en": "Cart for buffet displays.", "available": True, "category": "Arredi"},
    {"name": "Stufa a Piramide", "name_en": "Pyramid Patio Heater", "description": "Stufa a piramide per esterni.", "description_en": "Pyramid heater for outdoor use.", "available": True, "category": "Arredi"},
    {"name": "Braciere Rame", "name_en": "Copper Brazier", "description": "Braciere in rame.", "description_en": "Copper brazier.", "available": True, "category": "Arredi"},

    # --- Minuterie ---
    {"name": "Vassoi", "name_en": "Trays", "description": "Vassoi per servizio.", "description_en": "Serving trays.", "available": True, "category": "Minuterie"},
    {"name": "Coppe Champagne", "name_en": "Champagne Coupes", "description": "Coppe da champagne.", "description_en": "Champagne coupes.", "available": True, "category": "Minuterie"},
    {"name": "Cilindri", "name_en": "Cylinders", "description": "Cilindri decorativi.", "description_en": "Decorative cylinders.", "available": True, "category": "Minuterie"},
    {"name": "Pumi", "name_en": "Pumi", "description": "Pumi decorativi.", "description_en": "Decorative pumi (traditional Apulian ceramic buds).", "available": True, "category": "Minuterie"},
    {"name": "Tableau Mariage", "name_en": "Wedding Seating Chart", "description": "Tableau per la disposizione degli invitati.", "description_en": "Display board showing where guests are seated.", "available": True, "category": "Minuterie"},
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
        for data in CATEGORIES:
            categories[data["name"]] = Category.objects.create(**data)
            
        products = {}    
        for data in PRODUCTS:
            products[data['name']] = Product.objects.create(
                name=data['name'],
                # accesso diretto: tutti i prodotti del seed hanno la traduzione,
                # se ne manca una il seed si ferma con KeyError (meglio accorgersene subito)
                name_en=data['name_en'],
                description=data['description'],
                description_en=data['description_en'],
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
            
