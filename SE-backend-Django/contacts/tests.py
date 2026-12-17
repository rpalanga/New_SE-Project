from datetime import timedelta

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core import mail
from django.core.cache import cache
from django.utils import timezone
from rest_framework.test import APITestCase, APIClient

from catalog.models import Category, Product
from .models import Client, ClientItem


class ClientCreateApiTests(APITestCase):
    """POST /api/clients: la richiesta di preventivo inviata dal form del sito."""

    # Attributo di classe: lo stesso URL per tutti i test (SENZA barra finale, come in contacts/urls.py)
    url = "/api/clients"

    @classmethod
    def setUpTestData(cls):
        # Un prodotto vero da mettere tra gli items della richiesta
        category = Category.objects.create(name="Sedie", code="SE")
        cls.product = Product.objects.create(name="Sedia", description="Prova", category=category)

    def setUp(self):
        # Il throttle (5 richieste/minuto) conta nella CACHE, che NON si svuota tra un test e l'altro:
        # senza questa riga, dopo 5 POST in tutto il file i test successivi riceverebbero 429
        cache.clear()

    def valid_payload(self, **overrides):
        # Dati VALIDI di base; **overrides sostituisce solo i campi passati (es. website="...")
        data = {
            # Nome e cognome ora sono due campi separati
            "client_name": "Mario",
            "client_surname": "Rossi",
            "client_email": "mario@example.com",
            "client_cell": "+39 333 1234567",
            # Data sempre nel futuro, qualunque giorno si lancino i test
            "event_date": (timezone.localdate() + timedelta(days=30)).isoformat(),
            "message": "Vorrei un preventivo",
            "items": [{"product": self.product.pk, "quantity": 10}],
        }
        data.update(overrides)
        return data

    def test_valid_request_creates_client_and_sends_email(self):
        # format="json": items è una lista di oggetti, serve JSON (non un form classico)
        response = self.client.post(self.url, self.valid_payload(), format="json")
        self.assertEqual(response.status_code, 201)
        # Il cognome viene salvato davvero nel DB
        self.assertEqual(Client.objects.get().client_surname, "Rossi")
        # Nel DB: 1 richiesta e il suo prodotto con la quantità giusta
        self.assertEqual(Client.objects.count(), 1)
        item = ClientItem.objects.get()
        self.assertEqual(item.product, self.product)
        self.assertEqual(item.quantity, 10)
        # Email: nei test Django usa una casella finta (mail.outbox), non parte niente di vero
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("Mario Rossi", mail.outbox[0].subject)
        self.assertEqual(mail.outbox[0].to, settings.ADMIN_EMAIL)
        
    def test_missing_surname_rejected(self):
        data = self.valid_payload()
        del data["client_surname"]            # payload senza il cognome
        response = self.client.post(self.url, data, format="json")
        self.assertEqual(response.status_code, 400)
        self.assertIn("client_surname", response.json()["errors"])
        self.assertEqual(Client.objects.count(), 0)

    def test_honeypot_rejected(self):
        # Campo trappola compilato = bot → 400, niente salvato, niente email
        response = self.client.post(self.url, self.valid_payload(website="http://spam.example"), format="json")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(Client.objects.count(), 0)
        self.assertEqual(len(mail.outbox), 0)

    def test_past_event_date_rejected(self):
        yesterday = timezone.localdate() - timedelta(days=1)
        response = self.client.post(self.url, self.valid_payload(event_date=yesterday.isoformat()), format="json")
        self.assertEqual(response.status_code, 400)
        # L'errore è proprio sul campo event_date (chiave dentro "errors" della nostra risposta)
        self.assertIn("event_date", response.json()["errors"])

    def test_throttle_sixth_request(self):
        # 5 richieste nello stesso minuto sono permesse...
        for _ in range(5):
            self.client.post(self.url, self.valid_payload(), format="json")
        # ...la sesta no: 429 Too Many Requests
        response = self.client.post(self.url, self.valid_payload(), format="json")
        self.assertEqual(response.status_code, 429)
        
    def test_logged_in_user_can_send_without_csrf_token(self):
        # Sito e dashboard sullo stesso dominio: chi è loggato nella dashboard
        # manda al form anche il cookie di sessione. Il form pubblico non ha il
        # token CSRF, ma la richiesta deve passare lo stesso.
        # enforce_csrf_checks=True: di solito il client di test salta il controllo CSRF
        client = APIClient(enforce_csrf_checks=True)
        client.force_login(get_user_model().objects.create_user("admin", password="prova-1234"))
        response = client.post(self.url, self.valid_payload(), format="json")
        self.assertEqual(response.status_code, 201)
