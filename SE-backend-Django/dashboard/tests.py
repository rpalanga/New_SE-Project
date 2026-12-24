from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from django_otp import DEVICE_ID_SESSION_KEY
from django_otp.plugins.otp_totp.models import TOTPDevice

from catalog.models import Category, Product
from contacts.models import Client

class DashboardTestCase(TestCase):
    """ Base per i test della dashboard: un utente con la 2FA configurata"""
    
    @classmethod
    def setUpTestData(cls):
        # senza password nei test entriamo con il force_login
        cls.user = get_user_model().objects.create_user("staff")
        # Dispositivo TOTP già configurato = la 2FA è configurata
        cls.device = TOTPDevice.objects.create(user=cls.user, name="Test", confirmed=True)
        
    def login_verified(self):
        # 1) Login senza password (esiste solo nei test)
        self.client.force_login(self.user)
        # 2) "Verifica" senza codice: scriviamo in sessione il dispositivo usato,
        #    esattamente quello che fa otp_login() dopo un codice giusto
        session = self.client.session
        session[DEVICE_ID_SESSION_KEY] = self.device.persistent_id
        # session è una COPIA: senza save() la modifica non arriva alle richieste successive
        session.save()
        
class AccessTests(DashboardTestCase):
    """Chi può entrare nella dashboard: nessuno, solo password, password + codice"""
    
    def test_anonymous_redirected_to_login(self):
        home = reverse("dashboard:home")
        response = self.client.get(home)
        # f-string: /login/?next=/dashboard/
        self.assertRedirects(response, f"{reverse('login')}?next={home}")

    def test_password_only_redirected_to_verify(self):
        # Solo password (force_login), niente codice → OTPRequiredMixin manda alla verifica
        self.client.force_login(self.user)
        home = reverse("dashboard:home")
        response = self.client.get(home)
        self.assertRedirects(response, f"{reverse('dashboard:otp_verify')}?next={home}")

    def test_verified_user_sees_home(self):
        self.login_verified()
        response = self.client.get(reverse("dashboard:home"))
        self.assertEqual(response.status_code, 200)


class CategoryDeleteTests(DashboardTestCase):
    """Una categoria con prodotti (anche eliminati) non si può eliminare."""

    def setUp(self):
        self.login_verified()
        self.category = Category.objects.create(name="Sedie", code="SE")
        # args=[pk] riempie <int:pk> dell'URL → /dashboard/categorie/1/elimina/
        self.url = reverse("dashboard:category_delete", args=[self.category.pk])

    def test_category_with_products_is_not_deleted(self):
        Product.objects.create(name="Sedia", description="Prova", category=self.category)
        # follow=True: segue il redirect e restituisce la pagina finale (la lista con il messaggio)
        response = self.client.post(self.url, follow=True)
        self.assertTrue(Category.objects.filter(pk=self.category.pk).exists())
        self.assertContains(response, "Impossibile eliminare")

    def test_category_with_only_soft_deleted_products_is_not_deleted(self):
        # Prodotto creato e subito eliminato (soft delete): la vista controlla con all_objects
        Product.objects.create(name="Sedia", description="Prova", category=self.category).delete()
        self.client.post(self.url)
        self.assertTrue(Category.objects.filter(pk=self.category.pk).exists())

    def test_empty_category_is_deleted(self):
        response = self.client.post(self.url)
        self.assertRedirects(response, reverse("dashboard:category_list"))
        self.assertFalse(Category.objects.filter(pk=self.category.pk).exists())


class ClientDetailTests(DashboardTestCase):
    """Aprire il dettaglio di una richiesta la segna come letta."""

    def test_opening_detail_sets_read_at(self):
        self.login_verified()
        # "richiesta" e NON "client": self.client è già il browser finto dei test!
        richiesta = Client.objects.create(
            client_name="Mario",
            client_surname="Rossi",
            client_email="mario@example.com",
            event_date=timezone.localdate(),
            message="Vorrei un preventivo",
        )
        self.assertIsNone(richiesta.read_at)
        response = self.client.get(reverse("dashboard:client_detail", args=[richiesta.pk]))
        self.assertEqual(response.status_code, 200)
        # refresh_from_db: ricarica dal DB (l'oggetto in memoria non sa che la vista lo ha cambiato)
        richiesta.refresh_from_db()
        self.assertIsNotNone(richiesta.read_at)
        

class UserManagementTests(DashboardTestCase):
    """Solo il superuser gestisce i profili, e ne crea al massimo 3."""

    def setUp(self):
        self.login_verified()
        self.url = reverse("dashboard:user_create")

    def make_superuser(self):
        self.user.is_superuser = True
        self.user.save()

    def post_user(self, username):
        # Password finta, esiste solo nel database dei test
        return self.client.post(self.url, {
            "username": username,
            "password1": "Tavolo-Verde-92",
            "password2": "Tavolo-Verde-92",
        })

    def test_normal_user_gets_403(self):
        self.assertEqual(self.client.get(reverse("dashboard:user_list")).status_code, 403)
        self.assertEqual(self.client.get(self.url).status_code, 403)

    def test_anonymous_goes_to_login(self):
        self.client.logout()
        self.assertEqual(self.client.get(self.url).status_code, 302)

    def test_fourth_profile_is_refused(self):
        self.make_superuser()
        for n in range(3):
            self.assertRedirects(self.post_user(f"utente{n}"), reverse("dashboard:user_list"))
        # Richiesta diretta, senza bottone: la ferma il form
        response = self.post_user("utente3")
        self.assertContains(response, "massimo di 3 profili")
        self.assertEqual(get_user_model().objects.filter(is_superuser=False).count(), 3)

    def test_new_profile_has_no_admin_rights(self):
        self.make_superuser()
        self.post_user("cliente")
        account = get_user_model().objects.get(username="cliente")
        self.assertFalse(account.is_staff or account.is_superuser)
        # check_password rifà l'hash e lo confronta
        self.assertTrue(account.check_password("Tavolo-Verde-92"))

    def test_superuser_cannot_be_deleted(self):
        self.make_superuser()
        response = self.client.post(reverse("dashboard:user_delete", args=[self.user.pk]))
        self.assertEqual(response.status_code, 404)

    def test_profile_is_deleted(self):
        self.make_superuser()
        account = get_user_model().objects.create_user("cliente")
        self.client.post(reverse("dashboard:user_delete", args=[account.pk]))
        self.assertFalse(get_user_model().objects.filter(pk=account.pk).exists())

    def test_profile_can_be_recreated(self):
        self.make_superuser()
        for n in range(3):
            self.post_user(f"utente{n}")
        old = get_user_model().objects.get(username="utente0")
        TOTPDevice.objects.create(user=old, name="Vecchio telefono", confirmed=True)
        self.client.post(reverse("dashboard:user_delete", args=[old.pk]))
        # Stesso nome, ma è un utente nuovo e senza 2FA
        self.assertRedirects(self.post_user("utente0"), reverse("dashboard:user_list"))
        new = get_user_model().objects.get(username="utente0")
        self.assertNotEqual(new.pk, old.pk)
        self.assertFalse(TOTPDevice.objects.filter(name="Vecchio telefono").exists())
        
class LoginLockoutTests(TestCase):
    """Limite di tentativi al login (django-axes): 5 errori per utente + IP"""

    @classmethod
    def setUpTestData(cls):
        get_user_model().objects.create_user("cliente", password="Giusta-9876")

    def try_login(self, password, ip="10.0.0.1"):
        return self.client.post(
            reverse("login"),
            {"username": "cliente", "password": password},
            REMOTE_ADDR=ip,
        )

    def test_locked_after_five_failures(self):
        for _ in range(4):
            self.assertEqual(self.try_login("sbagliata").status_code, 200)
        # Il quinto errore blocca
        self.assertEqual(self.try_login("sbagliata").status_code, 429)
        # Da bloccati non passa nemmeno la password giusta
        response = self.try_login("Giusta-9876")
        self.assertContains(response, "Troppi tentativi", status_code=429)

    def test_other_ip_not_locked(self):
        for _ in range(5):
            self.try_login("sbagliata")
        response = self.try_login("Giusta-9876", ip="10.0.0.2")
        self.assertEqual(response.status_code, 302)