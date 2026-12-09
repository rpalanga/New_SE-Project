import shutil
from django.conf import settings
from django.core.files import File
from datetime import date, timedelta

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from catalog.models import Category, Product
from contacts.models import Contact, Client, ClientItem

SEED_IMAGES = settings.BASE_DIR / "seed_images"


CATEGORIES = [
    {
        "name": "Sedie",
        "code": "SE",
        "name_en": "Chairs",
        "description": "Sedute per cerimonie, ricevimenti e cene: dalla Chiavarina classica, "
        "anche oro e nera, alla Ghost trasparente, fino ai modelli in legno e rattan.",
        "description_en": "Seating for ceremonies, receptions and dinners: from the classic Chiavari chair, "
        "also in gold and black, to the clear Ghost chair and our wood and rattan designs.",
    },
    {
        "name": "Tavoli",
        "code": "TA",
        "name_en": "Tables",
        "description": "Tavoli tecnici tondi e rettangolari per banchetti, tavoli in legno "
        "dal gusto shabby e tavoli alti per l'aperitivo.",
        "description_en": "Round and rectangular banquet tables, shabby-chic wooden tables "
        "and poseur tables for drinks receptions.",
    },
    {
        "name": "Tavoli curvi",
        "code": "TC",
        "name_en": "Curved Tables",
        "description": "Moduli curvi da abbinare tra loro per creare tavolate su misura, "
        "in armonia con lo spazio: composizioni a S o circolari fino a 12 metri di diametro.",
        "description_en": "Curved modules that combine into bespoke banquet layouts shaped around your venue: "
        "serpentine or circular arrangements up to 12 metres across.",
    },
    {
        "name": "Pouf",
        "code": "PO",
        "name_en": "Poufs",
        "description": "Pouf cilindrici e a cubo, bianchi e neri, per aree lounge e angoli relax.",
        "description_en": "Round and cube poufs in white and black, ideal for lounge areas and relaxed corners.",
    },
    {
        "name": "Set e salotti",
        "code": "ST",
        "name_en": "Furniture Sets",
        "description": "Set coordinati di tavoli e sedute: dal bistrot pieghevole al ferro battuto, "
        "dagli sgabelli alti al salotto Luigi XVI.",
        "description_en": "Coordinated table and seating sets: from folding bistro sets and wrought iron "
        "to bar stools and a Louis XVI lounge suite.",
    },
    {
        "name": "Cerimonia e buffet",
        "code": "CB",
        "name_en": "Ceremony & Buffet",
        "description": "Panche da cerimonia, bancarelle buffet, backdrop in tessuto e pedane: "
        "gli elementi che danno forma al rito e al ricevimento.",
        "description_en": "Ceremony benches, buffet stands, fabric backdrops and platforms: "
        "the pieces that frame both the ceremony and the reception.",
    },
    {
        "name": "Luci",
        "code": "LU",
        "name_en": "Lighting",
        "description": "Cieli stellati, lampadari in cristallo e lampade da tavolo "
        "per illuminare la sera con atmosfera.",
        "description_en": "Fairy-light canopies, crystal chandeliers and table lamps "
        "to bring warmth and atmosphere to your evening.",
    },
    {
        "name": "Esterni",
        "code": "ES",
        "name_en": "Outdoor",
        "description": "Ombrelloni per ripararsi dal sole, stufe e bracieri per le serate più fresche.",
        "description_en": "Parasols for shade by day, patio heaters and fire pits for cooler evenings.",
    },
    {
        "name": "Tovaglie",
        "code": "TV",
        "name_en": "Tablecloths",
        "description": "Tovaglie in lino e cotone e coperture per tavoli alti: scegli dalle nostre "
        "palette la tonalità più adatta al tuo allestimento.",
        "description_en": "Linen and cotton tablecloths and covers for poseur tables: choose the shade "
        "from our palettes that best suits your setting.",
    },
    {
        "name": "Tovaglioli",
        "code": "TG",
        "name_en": "Napkins",
        "description": "Tovaglioli in cotone, mussola e toile de Jouy in tante tonalità, "
        "da abbinare alle tovaglie.",
        "description_en": "Cotton, muslin and toile de Jouy napkins in a range of colours, "
        "to pair with your tablecloths.",
    },
    {
        "name": "Mise en place",
        "code": "MP",
        "name_en": "Tableware",
        "description": "Bicchieri, posate e piatti per apparecchiare la tavola con cura, in ogni dettaglio.",
        "description_en": "Glassware, cutlery and plates to set the table beautifully, down to the last detail.",
    },
]

# Foto delle categorie (banner della variante C e card della Home).
# Dizionario SEPARATO da CATEGORIES: lì il seed usa Category.objects.create(**data)
# e una chiave in più lo farebbe fallire. Chiave = nome della categoria.
CATEGORY_IMAGES = {
    "Sedie": "01-sedute/_ambientazioni/sedie-1.jpg",
    "Tavoli": "02-tavoli/_ambientazioni/tavoli-1.jpg",
    "Tavoli curvi": "02-tavoli/_ambientazioni/tavoli-2.jpg",
    "Pouf": "01-sedute/pouf/pouf-cubo-bianco.png",
    "Set e salotti": "03-arredi-e-accessori/set/set-luigi-xvi.png",
    "Cerimonia e buffet": "03-arredi-e-accessori/_ambientazioni/arredi-1.jpg",
    "Luci": "03-arredi-e-accessori/luci/cielo-stellato.jpg",
    "Esterni": "03-arredi-e-accessori/_ambientazioni/arredi-4.jpg",
    "Tovaglie": "04-la-tavola/tovaglie/tovaglia-cotone-arancione.jpg",
    "Tovaglioli": "04-la-tavola/tovaglioli/tovagliolo-cotone-verde-bosco.jpg",
    "Mise en place": "05-mise-en-place/_ambientazioni/mise-en-place-1.jpg",
}

# name_en / description_en = traduzioni inglesi (inglese britannico: mercato UK)
PRODUCTS = [
    # --- Sedie (13) ---
    {
        "name": "Sedia Croce",
        "name_en": "Cross-back Chair",
        "description": "Sedia in legno con schienale a croce e seduta in paglia di Vienna.",
        "description_en": "Wooden chair with a cross back and a woven cane seat.",
        "available": True,
        "category": "Sedie",
        "image": "01-sedute/sedie/sedia-croce.png",
    },
    {
        "name": "Sedia Thonet",
        "name_en": "Thonet Bentwood Chair",
        "description": "La classica sedia Thonet in legno curvato, color mogano.",
        "description_en": "The classic Thonet bentwood chair in a mahogany finish.",
        "available": True,
        "category": "Sedie",
        "image": "01-sedute/sedie/sedia-thonet.png",
    },
    {
        "name": "Sedia Mhonet",
        "name_en": "Mhonet Chair",
        "description": "Sedia in legno naturale con schienale ovale a medaglione in rattan.",
        "description_en": "Natural wood chair with an oval rattan medallion back.",
        "available": True,
        "category": "Sedie",
        "image": "01-sedute/sedie/sedia-mhonet.png",
    },
    {
        "name": "Sedia Thonet nera",
        "name_en": "Black Thonet Bentwood Chair",
        "description": "Sedia Thonet in legno curvato nero, con seduta in paglia di Vienna.",
        "description_en": "Black Thonet bentwood chair with a woven cane seat.",
        "available": True,
        "category": "Sedie",
        "image": "01-sedute/sedie/sedia-thonet-nera.png",
    },
    {
        "name": "Sedia Ghost",
        "name_en": "Ghost Chair",
        "description": "Sedia trasparente in policarbonato con schienale a medaglione.",
        "description_en": "Clear polycarbonate chair with a medallion back.",
        "available": True,
        "category": "Sedie",
        "image": "01-sedute/sedie/sedia-ghost.png",
    },
    {
        "name": "Sedia Folder",
        "name_en": "Folding Bistro Chair",
        "description": "Sedia pieghevole con struttura in metallo e listelli in legno.",
        "description_en": "Folding chair with a metal frame and wooden slats.",
        "available": True,
        "category": "Sedie",
        "image": "01-sedute/sedie/sedia-folder.png",
    },
    {
        "name": "Sedia Chiavarina",
        "name_en": "White Chiavari Chair",
        "description": "Chiavarina bianca con cuscino: il classico intramontabile per cerimonie e ricevimenti.",
        "description_en": "White Chiavari chair with a seat pad: the timeless classic for ceremonies and receptions.",
        "available": True,
        "category": "Sedie",
        "image": "01-sedute/sedie/sedia-chiavarina.png",
    },
    {
        "name": "Sedia Chiavarina oro",
        "name_en": "Gold Chiavari Chair",
        "description": "Chiavarina in finitura oro, elegante per matrimoni e cene di gala.",
        "description_en": "Chiavari chair in a gold finish, an elegant choice for weddings and gala dinners.",
        "available": True,
        "category": "Sedie",
        "image": "01-sedute/sedie/sedia-chiavarina-oro.png",
    },
    {
        "name": "Sedia Chiavarina nera",
        "name_en": "Black Chiavari Chair",
        "description": "Chiavarina nera con cuscino nero, per allestimenti dal tono deciso.",
        "description_en": "Black Chiavari chair with a black seat pad, for a bold, striking look.",
        "available": True,
        "category": "Sedie",
        "image": "01-sedute/sedie/sedia-chiavarina-nera.png",
    },
    {
        "name": "Sedia City",
        "name_en": "City Chair",
        "description": "Sedia in metallo dorato con schienale ad anello e seduta imbottita bianca.",
        "description_en": "Gold metal chair with a ring back and a padded white seat.",
        "available": True,
        "category": "Sedie",
        "image": "01-sedute/sedie/sedia-city.png",
    },
    {
        "name": "Sedia Pisa",
        "name_en": "Pisa Chair",
        "description": "Sedia in ferro battuto scuro con cuscino bianco.",
        "description_en": "Dark wrought-iron chair with a white seat cushion.",
        "available": True,
        "category": "Sedie",
        "image": "01-sedute/sedie/sedia-pisa.png",
    },
    {
        "name": "Sedia Goya",
        "name_en": "Goya Chair",
        "description": "Sedia in legno naturale con schienale in rattan intrecciato.",
        "description_en": "Natural wood chair with a woven rattan back.",
        "available": True,
        "category": "Sedie",
        "image": "01-sedute/sedie/sedia-goya.png",
    },
    {
        "name": "Sedia Provenza",
        "name_en": "Provence Chair",
        "description": "Sedia pieghevole in ferro battuto bianco con schienale decorato in stile provenzale.",
        "description_en": "White wrought-iron folding chair with an ornate Provençal-style back.",
        "available": True,
        "category": "Sedie",
        "image": "01-sedute/sedie/sedia-provenza.png",
    },
    # --- Tavoli (5) ---
    {
        "name": "Tavolo tondo",
        "name_en": "Round Banquet Table",
        "description": "Tavolo tecnico tondo con piano effetto legno e gambe pieghevoli, ideale per banchetti.",
        "description_en": "Round banquet table with a wood-effect top and folding legs.",
        "available": True,
        "category": "Tavoli",
        "image": "02-tavoli/tavoli-tecnici/tavolo-tondo.png",
    },
    {
        "name": "Tavolo tecnico rettangolare",
        "name_en": "Rectangular Banquet Table",
        "description": "Tavolo tecnico rettangolare con piano effetto legno e gambe pieghevoli, per tavolate e banchetti.",
        "description_en": "Rectangular banquet table with a wood-effect top and folding legs, for long table layouts.",
        "available": True,
        "category": "Tavoli",
        "image": "02-tavoli/tavoli-tecnici/tavolo-tecnico-rettangolare.png",
    },
    {
        "name": "Tavolo Shabby Brown con cavalletti",
        "name_en": "Shabby Brown Trestle Table",
        "description": "Tavolo in legno dal gusto shabby, montato su cavalletti.",
        "description_en": "Shabby-chic wooden table on trestle legs.",
        "available": True,
        "category": "Tavoli",
        "image": "02-tavoli/tavoli-in-legno/tavolo-shabby-brown-con-cavalletti.png",
    },
    {
        "name": "Tavolo Shabby Brown",
        "name_en": "Shabby Brown Table",
        "description": "Tavolo in legno dal gusto shabby con gambe tornite.",
        "description_en": "Shabby-chic wooden table with turned legs.",
        "available": True,
        "category": "Tavoli",
        "image": "02-tavoli/tavoli-in-legno/tavolo-shabby-brown.png",
    },
    {
        "name": "Tavolo alto tondo 80 cm",
        "name_en": "Round Poseur Table 80 cm",
        "description": "Tavolo alto con piano tondo in legno di 80 cm di diametro e base bianca, per aperitivi e angoli cocktail.",
        "description_en": "Poseur table with an 80 cm round wooden top and a white base, for drinks receptions and cocktail corners.",
        "available": True,
        "category": "Tavoli",
        "image": "03-arredi-e-accessori/set/tavolo-alto-tondo.png",
    },
    # --- Tavoli curvi (3) ---
    # 3 tipi di modulo (confermato da Roberto): uno per la S, uno per il cerchio di 8 m, uno per quello di 12 m.
    # Le foto prodotto sono quelle delle composizioni: nel PDF il modulo del cerchio di 8 m ha la stessa foto di quello a S.
    {
        "name": "Tavolo curvo a S",
        "name_en": "Serpentine Curved Table",
        "description": "Modulo curvo pensato per le tavolate a S: più moduli abbinati creano una composizione scenografica, adattabile allo spazio.",
        "description_en": "Curved module designed for serpentine layouts: combine several to create a striking banquet arrangement that adapts to your space.",
        "available": True,
        "category": "Tavoli curvi",
        "image": "02-tavoli/tavoli-curvi/composizione-a-s.jpg",
    },
    {
        "name": "Tavolo curvo circolare 8 m",
        "name_en": "Circular Curved Table, 8 m",
        "description": "Modulo curvo per tavolate circolari: a cerchio completo la composizione misura 8 metri di diametro.",
        "description_en": "Curved module for circular layouts: a full circle measures 8 metres in diameter.",
        "available": True,
        "category": "Tavoli curvi",
        "image": "02-tavoli/tavoli-curvi/composizione-circolare-8-m.jpg",
    },
    {
        "name": "Tavolo curvo circolare 12 m",
        "name_en": "Circular Curved Table, 12 m",
        "description": "Modulo curvo dalla curvatura più ampia per tavolate circolari: a cerchio completo la composizione misura 12 metri di diametro.",
        "description_en": "Curved module with a wider arc for circular layouts: a full circle measures 12 metres in diameter.",
        "available": True,
        "category": "Tavoli curvi",
        "image": "02-tavoli/tavoli-curvi/composizione-circolare-12-m.jpg",
    },
    # --- Pouf (3) ---
    {
        "name": "Pouf cilindro nero",
        "name_en": "Black Round Pouf",
        "description": "Pouf cilindrico con rivestimento nero.",
        "description_en": "Round pouf with a black upholstered cover.",
        "available": True,
        "category": "Pouf",
        "image": "01-sedute/pouf/pouf-cilindro-nero.png",
    },
    {
        "name": "Pouf cilindro bianco",
        "name_en": "White Round Pouf",
        "description": "Pouf cilindrico con rivestimento bianco.",
        "description_en": "Round pouf with a white upholstered cover.",
        "available": True,
        "category": "Pouf",
        "image": "01-sedute/pouf/pouf-cilindro-bianco.png",
    },
    {
        "name": "Pouf cubo bianco",
        "name_en": "White Cube Pouf",
        "description": "Pouf a cubo con rivestimento bianco.",
        "description_en": "Cube pouf with a white upholstered cover.",
        "available": True,
        "category": "Pouf",
        "image": "01-sedute/pouf/pouf-cubo-bianco.png",
    },
    # --- Set e salotti (5) ---
    {
        "name": "Set Folder",
        "name_en": "Folding Bistro Set",
        "description": "Tavolino quadrato e due sedie pieghevoli in metallo e legno.",
        "description_en": "Square bistro table with two folding chairs in metal and wood.",
        "available": True,
        "category": "Set e salotti",
        "image": "03-arredi-e-accessori/set/set-folder.png",
    },
    {
        "name": "Set in ferro battuto",
        "name_en": "Wrought Iron Bistro Set",
        "description": "Tavolino tondo e due sedie pieghevoli in ferro battuto bianco, dal gusto romantico.",
        "description_en": "Round table and two folding chairs in white wrought iron, with a romantic feel.",
        "available": True,
        "category": "Set e salotti",
        "image": "03-arredi-e-accessori/set/set-in-ferro-battuto.png",
    },
    {
        "name": "Set Vera",
        "name_en": "Vera Bar Set",
        "description": "Tavolo alto e sgabelli bianchi dal design essenziale.",
        "description_en": "White high table and bar stools with a clean, minimal design.",
        "available": True,
        "category": "Set e salotti",
        "image": "03-arredi-e-accessori/set/set-vera.png",
    },
    {
        "name": "Set Country",
        "name_en": "Country Bar Set",
        "description": "Tavolo alto in legno e metallo con due sgabelli coordinati, in stile country.",
        "description_en": "Country-style high table in wood and metal with two matching bar stools.",
        "available": True,
        "category": "Set e salotti",
        "image": "03-arredi-e-accessori/set/set-country.png",
    },
    {
        "name": "Set Luigi XVI",
        "name_en": "Louis XVI Lounge Set",
        "description": "Salotto in stile Luigi XVI: divanetto e due poltrone capitonné bianche con struttura in legno intagliato.",
        "description_en": "Louis XVI-style lounge set: a loveseat and two armchairs in white button-tufted upholstery with carved wooden frames.",
        "available": True,
        "category": "Set e salotti",
        "image": "03-arredi-e-accessori/set/set-luigi-xvi.png",
    },
    # --- Cerimonia e buffet (4) ---
    {
        "name": "Panca da cerimonia",
        "name_en": "Ceremony Bench",
        "description": "Panca in legno naturale per la cerimonia, semplice ed elegante.",
        "description_en": "Natural wooden bench for ceremony seating, simple and elegant.",
        "available": True,
        "category": "Cerimonia e buffet",
        "image": "03-arredi-e-accessori/cerimonia-e-buffet/panca-da-cerimonia.png",
    },
    {
        "name": "Bancarella buffet",
        "name_en": "Rustic Buffet Stand",
        "description": "Struttura in legno con scale laterali e piano d'appoggio, per allestire buffet e angoli dolci.",
        "description_en": "Wooden stand with ladder sides and a serving top, for buffets and dessert corners.",
        "available": True,
        "category": "Cerimonia e buffet",
        "image": "03-arredi-e-accessori/cerimonia-e-buffet/bancarella-buffet.png",
    },
    {
        "name": "Backdrop drappeggio amaranto",
        "name_en": "Burgundy Draped Backdrop",
        "description": "Fondale in tessuto drappeggiato color amaranto, per cerimonie e tavoli degli sposi.",
        "description_en": "Draped fabric backdrop in deep burgundy, for ceremonies and top tables.",
        "available": True,
        "category": "Cerimonia e buffet",
        "image": "03-arredi-e-accessori/backdrop/drappeggio-amaranto.jpg",
    },
    {
        "name": "Backdrop drappeggio marrone",
        "name_en": "Chocolate Brown Draped Backdrop",
        "description": "Fondale in tessuto drappeggiato color marrone, per cerimonie e tavoli degli sposi.",
        "description_en": "Draped fabric backdrop in chocolate brown, for ceremonies and top tables.",
        "available": True,
        "category": "Cerimonia e buffet",
        "image": "03-arredi-e-accessori/backdrop/drappeggio-marrone.jpg",
    },
    {
        "name": "Pedana circolare",
        "name_en": "Round Platform",
        "description": "Pedana circolare con diametro di 2 m o 4 m. La passerella è personalizzabile: lunghezza, larghezza e finitura si adattano allo spazio e al tuo allestimento.",
        "description_en": "Round platform available in 2 m or 4 m diameter. The walkway is made to measure: length, width and finish are tailored to your venue and styling.",
        "available": True,
        "category": "Cerimonia e buffet",
        "image": "03-arredi-e-accessori/pedana/pedana-circolare.jpg",
    },
    # --- Luci (3) ---
    {
        "name": "Cielo stellato",
        "name_en": "Starry Sky Canopy",
        "description": "Copertura di luci a cascata sopra la tavolata; forma e composizione sono personalizzabili.",
        "description_en": "A canopy of cascading fairy lights above your tables; shape and layout can be tailored.",
        "available": True,
        "category": "Luci",
        "image": "03-arredi-e-accessori/luci/cielo-stellato.jpg",
    },
    {
        "name": "Lampadario da tavolo",
        "name_en": "Crystal Table Lamp",
        "description": "Lampada da tavolo a forma di lampadario, con gocce di cristallo e base nera.",
        "description_en": "Chandelier-style table lamp with crystal drops and a black base.",
        "available": True,
        "category": "Luci",
        "image": "03-arredi-e-accessori/luci/lampadario-da-tavolo.png",
    },
    {
        "name": "Lampadario",
        "name_en": "Chandelier on Arched Stand",
        "description": "Lampadario in cristallo sospeso su piantana ad arco, per illuminare i tavoli all'aperto.",
        "description_en": "Crystal chandelier hung from an arched floor stand, to light outdoor tables.",
        "available": True,
        "category": "Luci",
        "image": "03-arredi-e-accessori/luci/lampadario.jpg",
    },
    # --- Esterni (4) ---
    {
        "name": "Ombrellone a pagoda ondulato",
        "name_en": "Scalloped Pagoda Parasol",
        "description": "Ombrellone a pagoda in tessuto chiaro con balza ondulata.",
        "description_en": "Pagoda parasol in a light-coloured fabric with a scalloped valance.",
        "available": True,
        "category": "Esterni",
        "image": "03-arredi-e-accessori/ombrelloni/ombrellone-a-pagoda-ondulato.jpg",
    },
    {
        "name": "Ombrellone a piede decentrato 3x3",
        "name_en": "Cantilever Parasol 3 x 3 m",
        "description": "Ombrellone 3x3 m con palo laterale, che lascia libero lo spazio sotto la tela.",
        "description_en": "3 x 3 m cantilever parasol with a side pole, leaving the shaded area clear.",
        "available": True,
        "category": "Esterni",
        "image": "03-arredi-e-accessori/ombrelloni/ombrellone-piede-decentrato-3x3.jpg",
    },
    {
        "name": "Stufa a piramide",
        "name_en": "Pyramid Patio Heater",
        "description": "Stufa da esterno a piramide con fiamma a vista.",
        "description_en": "Pyramid patio heater with a visible flame.",
        "available": True,
        "category": "Esterni",
        "image": "03-arredi-e-accessori/riscaldamento/stufa-a-piramide.png",
    },
    {
        "name": "Braciere in rame",
        "name_en": "Copper Fire Pit",
        "description": "Braciere in rame su treppiede, per creare un punto fuoco suggestivo.",
        "description_en": "Copper fire pit on a tripod stand, for an inviting outdoor focal point.",
        "available": True,
        "category": "Esterni",
        "image": "03-arredi-e-accessori/riscaldamento/braciere-in-rame.png",
    },
    # --- Tovaglie (9) ---
    {
        "name": "Tovaglia in lino bianco",
        "name_en": "White Linen Tablecloth",
        "description": "Tovaglia in lino, colore bianco.",
        "description_en": "Linen tablecloth in white.",
        "available": True,
        "category": "Tovaglie",
        "image": "04-la-tavola/tovaglie/tovaglia-lino-bianco.jpg",
    },
    {
        "name": "Tovaglia in lino mocaccino",
        "name_en": "Mocha Linen Tablecloth",
        "description": "Tovaglia in lino, colore mocaccino.",
        "description_en": "Linen tablecloth in mocha.",
        "available": True,
        "category": "Tovaglie",
        "image": "04-la-tavola/tovaglie/tovaglia-lino-mocaccino.jpg",
    },
    {
        "name": "Tovaglia in cotone bianco",
        "name_en": "White Cotton Tablecloth",
        "description": "Tovaglia in cotone, colore bianco.",
        "description_en": "Cotton tablecloth in white.",
        "available": True,
        "category": "Tovaglie",
        "image": "04-la-tavola/tovaglie/tovaglia-cotone-bianco.jpg",
    },
    {
        "name": "Tovaglia in cotone marrone",
        "name_en": "Brown Cotton Tablecloth",
        "description": "Tovaglia in cotone, colore marrone.",
        "description_en": "Cotton tablecloth in brown.",
        "available": True,
        "category": "Tovaglie",
        "image": "04-la-tavola/tovaglie/tovaglia-cotone-marrone.jpg",
    },
    {
        "name": "Tovaglia in cotone arancione",
        "name_en": "Orange Cotton Tablecloth",
        "description": "Tovaglia in cotone, colore arancione.",
        "description_en": "Cotton tablecloth in orange.",
        "available": True,
        "category": "Tovaglie",
        "image": "04-la-tavola/tovaglie/tovaglia-cotone-arancione.jpg",
    },
    {
        "name": "Tovaglia in cotone verde",
        "name_en": "Green Cotton Tablecloth",
        "description": "Tovaglia in cotone, colore verde.",
        "description_en": "Cotton tablecloth in green.",
        "available": True,
        "category": "Tovaglie",
        "image": "04-la-tavola/tovaglie/tovaglia-cotone-verde.png",
    },
    {
        "name": "Tovaglia tavolo alto arancione a righe",
        "name_en": "Orange Striped Poseur Table Cover",
        "description": "Copertura per tavolo alto, arancione a righe.",
        "description_en": "Poseur table cover with orange stripes.",
        "available": True,
        "category": "Tovaglie",
        "image": "04-la-tavola/tovaglie/tovaglia-tavolo-alto-arancione-a-righe.jpg",
    },
    {
        "name": "Tovaglia tavolo alto toile de Jouy gialla",
        "name_en": "Yellow Toile de Jouy Poseur Table Cover",
        "description": "Copertura per tavolo alto con motivo toile de Jouy giallo.",
        "description_en": "Poseur table cover in a yellow toile de Jouy print.",
        "available": True,
        "category": "Tovaglie",
        "image": "04-la-tavola/tovaglie/tovaglia-tavolo-alto-toile-de-jouy-gialla.jpg",
    },
    {
        "name": "Tovaglia tavolo alto toile de Jouy azzurra",
        "name_en": "Blue Toile de Jouy Poseur Table Cover",
        "description": "Copertura per tavolo alto con motivo toile de Jouy azzurro.",
        "description_en": "Poseur table cover in a blue toile de Jouy print.",
        "available": True,
        "category": "Tovaglie",
        "image": "04-la-tavola/tovaglie/tovaglia-tavolo-alto-toile-de-jouy-azzurra.jpg",
    },
    # --- Tovaglioli (10) ---
    {
        "name": "Tovagliolo in cotone bianco",
        "name_en": "White Cotton Napkin",
        "description": "Tovagliolo in cotone, colore bianco.",
        "description_en": "Cotton napkin in white.",
        "available": True,
        "category": "Tovaglioli",
        "image": "04-la-tavola/tovaglioli/tovagliolo-cotone-bianco.jpg",
    },
    {
        "name": "Tovagliolo in cotone melone",
        "name_en": "Melon Cotton Napkin",
        "description": "Tovagliolo in cotone, colore melone.",
        "description_en": "Cotton napkin in melon.",
        "available": True,
        "category": "Tovaglioli",
        "image": "04-la-tavola/tovaglioli/tovagliolo-cotone-melone.jpg",
    },
    {
        "name": "Tovagliolo in cotone verde bosco",
        "name_en": "Forest Green Cotton Napkin",
        "description": "Tovagliolo in cotone, colore verde bosco.",
        "description_en": "Cotton napkin in forest green.",
        "available": True,
        "category": "Tovaglioli",
        "image": "04-la-tavola/tovaglioli/tovagliolo-cotone-verde-bosco.jpg",
    },
    {
        "name": "Tovagliolo in cotone arancione mandarino",
        "name_en": "Mandarin Orange Cotton Napkin",
        "description": "Tovagliolo in cotone, colore arancione mandarino.",
        "description_en": "Cotton napkin in mandarin orange.",
        "available": True,
        "category": "Tovaglioli",
        "image": "04-la-tavola/tovaglioli/tovagliolo-cotone-arancione-mandarino.jpg",
    },
    {
        "name": "Tovagliolo in cotone rosa gamberone",
        "name_en": "Coral Pink Cotton Napkin",
        "description": "Tovagliolo in cotone, colore rosa gamberone.",
        "description_en": "Cotton napkin in coral pink.",
        "available": True,
        "category": "Tovaglioli",
        "image": "04-la-tavola/tovaglioli/tovagliolo-cotone-rosa-gamberone.jpg",
    },
    {
        "name": "Tovagliolo in cotone celeste orizzonte",
        "name_en": "Horizon Blue Cotton Napkin",
        "description": "Tovagliolo in cotone, colore celeste orizzonte.",
        "description_en": "Cotton napkin in horizon blue.",
        "available": True,
        "category": "Tovaglioli",
        "image": "04-la-tavola/tovaglioli/tovagliolo-cotone-celeste-orizzonte.jpg",
    },
    {
        "name": "Tovagliolo toile de Jouy",
        "name_en": "Toile de Jouy Napkin",
        "description": "Tovagliolo bianco con motivo toile de Jouy color ocra.",
        "description_en": "White napkin with an ochre toile de Jouy print.",
        "available": True,
        "category": "Tovaglioli",
        "image": "04-la-tavola/tovaglioli/tovagliolo-toile-de-jouy.jpg",
    },
    {
        "name": "Tovagliolo in mussola rosa antico",
        "name_en": "Dusty Rose Muslin Napkin",
        "description": "Tovagliolo in mussola, colore rosa antico.",
        "description_en": "Muslin napkin in dusty rose.",
        "available": True,
        "category": "Tovaglioli",
        "image": "04-la-tavola/tovaglioli/tovagliolo-mussola-rosa-antico.jpg",
    },
    {
        "name": "Tovagliolo in mussola celeste",
        "name_en": "Pale Blue Muslin Napkin",
        "description": "Tovagliolo in mussola, colore celeste.",
        "description_en": "Muslin napkin in pale blue.",
        "available": True,
        "category": "Tovaglioli",
        "image": "04-la-tavola/tovaglioli/tovagliolo-mussola-celeste.jpg",
    },
    {
        "name": "Tovagliolo rustico celeste cenere",
        "name_en": "Ash Blue Rustic Napkin",
        "description": "Tovagliolo dalla trama rustica, colore celeste cenere.",
        "description_en": "Rustic-weave napkin in ash blue.",
        "available": True,
        "category": "Tovaglioli",
        "image": "04-la-tavola/tovaglioli/tovagliolo-rustico-celeste-cenere.jpg",
    },
    # --- Mise en place (7) ---
    {
        "name": "Bicchieri Timeless",
        "name_en": "Timeless Glassware",
        "description": "Serie di bicchieri in vetro rigato: tumbler, calice e flute.",
        "description_en": "Ribbed glassware collection: tumbler, wine glass and champagne flute.",
        "available": True,
        "category": "Mise en place",
        "image": "05-mise-en-place/bicchieri/bicchieri-timeless.png",
    },
    {
        "name": "Bicchieri Adagio",
        "name_en": "Adagio Glassware",
        "description": "Serie di bicchieri dal disegno classico intagliato: tumbler, calice e flute.",
        "description_en": "Classic cut-glass collection: tumbler, wine glass and champagne flute.",
        "available": True,
        "category": "Mise en place",
        "image": "05-mise-en-place/bicchieri/bicchieri-adagio.png",
    },
    {
        "name": "Bicchieri Inalto",
        "name_en": "Inalto Glassware",
        "description": "Serie di bicchieri dalle linee pulite e moderne: tumbler, calici e flute.",
        "description_en": "Clean, modern glassware collection: tumbler, wine glasses and champagne flute.",
        "available": True,
        "category": "Mise en place",
        "image": "05-mise-en-place/bicchieri/bicchieri-inalto.png",
    },
    {
        "name": "Posate Sveva",
        "name_en": "Sveva Cutlery",
        "description": "Posate dal profilo classico: forchetta, coltello e cucchiaio, anche in versione dessert.",
        "description_en": "Classic cutlery: fork, knife and spoon, also available in dessert size.",
        "available": True,
        "category": "Mise en place",
        "image": "05-mise-en-place/posate/servizio-sveva.png",
    },
    {
        "name": "Posate Atena",
        "name_en": "Atena Cutlery",
        "description": "Posate dalle linee moderne e squadrate: forchetta, coltello e cucchiaio, anche in versione dessert.",
        "description_en": "Modern, clean-lined cutlery: fork, knife and spoon, also available in dessert size.",
        "available": True,
        "category": "Mise en place",
        "image": "05-mise-en-place/posate/servizio-atena.png",
    },
    {
        "name": "Piatti Maxwell",
        "name_en": "Maxwell Dinnerware",
        "description": "Piatti bianchi: sottopiatto, piano, fondo, pane e dessert.",
        "description_en": "White dinnerware: charger, dinner plate, soup plate, side plate and dessert plate.",
        "available": True,
        "category": "Mise en place",
        "image": "05-mise-en-place/piatti/piatti-maxwell.png",
    },
    {
        "name": "Piatti Pearl",
        "name_en": "Pearl Dinnerware",
        "description": "Piatti bianchi dalla linea elegante: sottopiatto, piano, fondo, pane e dessert.",
        "description_en": "Elegant white dinnerware: charger, dinner plate, soup plate, side plate and dessert plate.",
        "available": True,
        "category": "Mise en place",
        "image": "05-mise-en-place/piatti/piatti-pearl.png",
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
        "name": "Piter",
        "email": "piter.bello@libero.it",
        "cell": "3456789124",
        "address": "via Modello 2",
    },
]

CLIENTS = [
    {
        # Nome e cognome separati, come nel modello Client (client_surname è obbligatorio)
        "client_name": "Giulia",
        "client_surname": "Bianchi",
        "client_email": "giulia.bianchi@example.com",
        "client_cell": "3331234567",
        "event_date": date(2027, 6, 12),
        "message": "Buongiorno, ci sposiamo a giugno.\nVorremmo sedie chiavarine e tavoli tondi per 120 invitati.",
        "items": [
            ("Sedia Chiavarina oro", 120),
            ("Tavolo tondo", 12),
            ("Tovaglia in lino bianco", 12),
        ],
        "days_ago": 1,
    },
    {
        "client_name": "Marco",
        "client_surname": "Esposito",
        "client_email": "marco.esposito@example.com",
        "client_cell": "",
        "event_date": date(2027, 3, 20),
        "message": "Salve, per una cena aziendale all'aperto servono anche delle stufe. È possibile la consegna?",
        "items": [
            ("Tavolo tecnico rettangolare", 8),
            ("Sedia Folder", 60),
            ("Stufa a piramide", 4),
        ],
        "days_ago": 3,
    },
    {
        "client_name": "Anna",
        "client_surname": "Russo",
        "client_email": "anna.russo@example.com",
        "client_cell": "3479876543",
        "event_date": date(2027, 5, 8),
        "message": "Vorrei un preventivo per un set country per la festa di compleanno di mia figlia.",
        "items": [("Set Country", 2)],
        "days_ago": 6,
    },
    {
        "client_name": "Luca",
        "client_surname": "Verdi",
        "client_email": "luca.verdi@example.com",
        "client_cell": "3201122334",
        "event_date": date(2027, 2, 14),
        "message": "Mi servono informazioni sui tavoli curvi per un evento a San Valentino.",
        "items": [("Tavolo curvo a S", 1), ("Sedia Ghost", 30)],
        "days_ago": 10,  # più vecchia di 7 giorni → NON conta tra le nuove
    },
    {
        "client_name": "Sara",
        "client_surname": "Colombo",
        "client_email": "sara.colombo@example.com",
        "client_cell": "",
        "event_date": date(2027, 1, 16),
        "message": "Avete disponibilità di Bicchieri Timeless per un brindisi di 80 persone?",
        "items": [("Bicchieri Timeless", 80), ("Tavolo alto tondo 80 cm", 5)],
        "days_ago": 20,
    },
    {
        # Cognome composto: utile per provare la ricerca della dashboard su "De Luca"
        "client_name": "Paolo",
        "client_surname": "De Luca",
        "client_email": "paolo.deluca@example.com",
        "client_cell": "3395566778",
        "event_date": date(2027, 4, 2),
        "message": "Solo una domanda: fate anche il montaggio?",
        "items": [],  # richiesta senza prodotti: deve funzionare anche così
        "days_ago": 30,
    },
]


class Command(BaseCommand):
    help = "Popola il database con i dati di esempio"

    def add_arguments(self, parser):
        parser.add_argument(
            "--reset", action="store_true", help="Svuota le tabelle prima di popolarle"
        )

    @transaction.atomic
    def handle(self, *args, **options):
        if options["reset"]:
            Client.objects.all().delete()
            Product.all_objects.all().delete()
            shutil.rmtree(settings.MEDIA_ROOT / "products", ignore_errors=True)
            Category.objects.all().delete()
            # ignore_errors: non fallisce se la cartella non c'è
            shutil.rmtree(settings.MEDIA_ROOT / "categories", ignore_errors=True)
            Contact.objects.all().delete()
            self.stdout.write("Tabelle Svuotate")

        categories = {}
        for data in CATEGORIES:
            category = Category.objects.create(**data)
            path = SEED_IMAGES / CATEGORY_IMAGES[data["name"]]
            if path.exists():
                with path.open("rb") as f:
                    category.img.save(path.name, File(f), save=True)
            else:
                self.stdout.write(
                    self.style.WARNING(
                        f"Foto mancante: {CATEGORY_IMAGES[data['name']]}"
                    )
                )
            categories[data["name"]] = category

        products = {}
        for data in PRODUCTS:
            product = Product.objects.create(
                name=data["name"],
                # accesso diretto: tutti i prodotti del seed hanno la traduzione,
                # se ne manca una il seed si ferma con KeyError (meglio accorgersene subito)
                name_en=data["name_en"],
                description=data["description"],
                description_en=data["description_en"],
                available=data["available"],
                category=categories[data["category"]],
            )
            path = SEED_IMAGES / data["image"]
            if path.exists():
                # "rb" = lettura binaria (è un'immagine)
                with path.open("rb") as f:
                    product.img.save(path.name, File(f), save=True)
            else:
                self.stdout.write(self.style.WARNING(f"Foto mancante: {data['image']}"))
            products[data["name"]] = product

        for data in CONTACTS:
            Contact.objects.create(**data)

        now = timezone.now()
        for data in CLIENTS:
            data = dict(data)
            items = data.pop("items")
            days_ago = data.pop("days_ago")

            client = Client.objects.create(**data)

            Client.objects.filter(pk=client.pk).update(
                created_at=now - timedelta(days=days_ago)
            )

            for product_name, quantity in items:
                ClientItem.objects.create(
                    client=client,
                    product=products[product_name],
                    quantity=quantity,
                )

        self.stdout.write(
            self.style.SUCCESS(
                f"Creati: {Category.objects.count()} categorie, "
                f"{Product.objects.count()} prodotti, "
                f"{Contact.objects.count()} contatti, "
                f"{Client.objects.count()} richieste clienti, "
                f"{ClientItem.objects.count()} righe prodotto"
            )
        )
