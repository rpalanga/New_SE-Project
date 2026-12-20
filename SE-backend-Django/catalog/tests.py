from django.test import TestCase
from rest_framework.test import APITestCase

from .models import Category, Product


class ProductCodeTest(TestCase):
    """Codice prodotto automatico: prefisso della categoria + numero a 3 cifre."""

    @classmethod
    def setUpTestData(cls):
        # UNA volta per tutta la classe: la categoria serve a tutti i test qui sotto
        cls.category = Category.objects.create(name="Sedie", code="SE")

    def test_code_is_generated_in_sequence(self):
        first = Product.objects.create(
            name="Sedia A", description="Prova", category=self.category
        )
        second = Product.objects.create(
            name="Sedia B", description="Prova", category=self.category
        )
        # assertEqual(valore_ottenuto, valore_atteso)
        self.assertEqual(first.code, "SE001")
        self.assertEqual(second.code, "SE002")

    def test_code_continues_after_soft_delete(self):
        first = Product.objects.create(
            name="Sedia A", description="Prova", category=self.category
        )
        # assertEqual(valore_ottenuto, valore_atteso)
        first.delete()
        second = Product.objects.create(
            name="Sedia B", description="Prova", category=self.category
        )
        self.assertEqual(second.code, "SE002")

    def test_overlapping_prefixes_do_not_mix(self):
        # Categoria con prefisso ch inizia come "SE": code__startwith = "SE" trova anche "SE001"
        sedute = Category.objects.create(name="Sedute", code="SED")
        Product.objects.create(name="Sgabello", description="Prova", category=sedute)
        # Oggi qui esplode = last.code = SED001, "D0001" non è un numero -> Value Error
        chair = Product.objects.create(
            name="Sedia A", description="Prova", category=self.category
        )
        self.assertEqual(chair.code, "SE001")

    def test_code_after_999(self):
        # Il codice dato a mano salta la generazione automatica (if not self.code)
        Product.objects.create(
            name="Sedia 999", description="Prova", category=self.category, code="SE999"
        )
        first = Product.objects.create(
            name="Sedia A", description="Prova", category=self.category
        )
        # Oggi: in ordine ALFABETICO "SE999" > "SE1000", quindi il secondo riparte da SE999 -> SE1000 duplicato
        second = Product.objects.create(
            name="Sedia B", description="Prova", category=self.category
        )
        self.assertEqual(first.code, "SE1000")
        self.assertEqual(second.code, "SE1001")


class SoftDeleteTests(APITestCase):
    """Un prodotto eliminato sparisce da objects e dall'API, ma resta in all_objects."""

    @classmethod
    def setUpTestData(cls):
        cls.category = Category.objects.create(name="Sedie", code="SE")

    def setUp(self):
        # PRIMA di ogni test: uno visibile e uno eliminato, così controlliamo entrambi i casi
        self.visible = Product.objects.create(
            name="Sedia visibile", description="Prova", category=self.category
        )
        self.deleted = Product.objects.create(
            name="Sedia eliminata", description="Prova", category=self.category
        )
        self.deleted.delete()

    def test_managers(self):
        # objects (ProductManager) filtra delated_at__isnull=True e non lo trova
        self.assertFalse(Product.objects.filter(pk=self.deleted.pk).exists())
        # all_objects (Manager normale) vede tutto
        self.assertTrue(Product.all_objects.filter(pk=self.deleted.pk).exists())
        self.assertIsNotNone(Product.all_objects.get(pk=self.deleted.pk).deleted_at)

    def test_api_excludes_deleted_product(self):
        # self.client qui è un APiCLient (perchè la clesse è ApiTestCase)
        response = self.client.get("/api/products")
        self.assertEqual(response.status_code, 200)
        # list comprehension con "for": i codici di tutti i prodotti restituiti
        codes = [product["code"] for product in response.json()["results"]]
        self.assertIn(self.visible.code, codes)
        self.assertNotIn(self.deleted.code, codes)


class CategoryApiTest(APITestCase):
    """L'Api delle categorie risponde e contiene la traduzione inglese"""

    @classmethod
    def setUpTestData(cls):
        Category.objects.create(name="Sedie", name_en="Chairs", code="SE")

    def test_list_contains_name_en(self):
        # URL SENZA barra finale: è cosi in catalog/urls.py (nuxt chiamerà api/categories)
        response = self.client.get("/api/categories")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data["success"])
        self.assertEqual(data["results"][0]["name_en"], "Chairs")


class CategorySlugTest(TestCase):
    """Slug automatici di Category: IT da name, EN da name_en."""

    def test_slug_is_generated_from_name(self):
        category = Category.objects.create(name="Sedie Pieghevoli", code="SP")
        # slugify: minuscolo, spazi -> "-"
        self.assertEqual(category.slug, "sedie-pieghevoli")

    def test_slug_removes_accents_and_symbols(self):
        category = Category.objects.create(name="Più Pouf & Sgabelli", code="PP")
        # "ù" -> "u", "&" eliminato, trattini doppi ridotti a uno
        self.assertEqual(category.slug, "piu-pouf-sgabelli")

    def test_duplicate_name_gets_suffix(self):
        first = Category.objects.create(name="Sedie", code="SE")
        second = Category.objects.create(name="Sedie", code="SE2")
        # Stesso nome -> lo slug non può ripetersi (unique): suffisso numerico
        self.assertEqual(first.slug, "sedie")
        self.assertEqual(second.slug, "sedie-2")

    def test_slug_en_is_generated_from_name_en(self):
        category = Category.objects.create(name="Sedie", name_en="Chairs", code="SE")
        self.assertEqual(category.slug_en, "chairs")

    def test_slug_en_is_none_without_name_en(self):
        # Due categorie senza traduzione: se fosse "" il vincolo unique esploderebbe
        first = Category.objects.create(name="Sedie", code="SE")
        second = Category.objects.create(name="Tavoli", code="TA")
        self.assertIsNone(first.slug_en)
        self.assertIsNone(second.slug_en)

    def test_slug_does_not_change_when_name_changes(self):
        category = Category.objects.create(name="Sedie", code="SE")
        category.name = "Sedie da evento"
        category.save()
        # Lo slug è l'URL pubblico: una volta creato non cambia (i link restano validi)
        self.assertEqual(category.slug, "sedie")


class CategoryApiSlugTest(APITestCase):
    """API: slug e descrizioni nella lista, dettaglio cercato per slug."""

    @classmethod
    def setUpTestData(cls):
        cls.category = Category.objects.create(
            name="Sedie",
            name_en="Chairs",
            code="SE",
            description="Sedie per ogni evento.",
            description_en="Chairs for every event.",
        )

    def test_list_contains_slug_and_descriptions(self):
        response = self.client.get("/api/categories")
        item = response.json()["results"][0]
        # Controllo i campi nuovi uno per uno
        self.assertEqual(item["slug"], "sedie")
        self.assertEqual(item["slug_en"], "chairs")
        self.assertEqual(item["description"], "Sedie per ogni evento.")
        self.assertEqual(item["description_en"], "Chairs for every event.")

    def test_detail_by_slug(self):
        response = self.client.get("/api/categories/sedie")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["result"]["name"], "Sedie")

    def test_detail_by_slug_en(self):
        # /en/categorie/chairs in Nuxt chiederà proprio questo
        response = self.client.get("/api/categories/chairs")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["result"]["name"], "Sedie")

    def test_detail_unknown_slug_returns_404(self):
        response = self.client.get("/api/categories/non-esiste")
        self.assertEqual(response.status_code, 404)
        self.assertFalse(response.json()["success"])

class ImageUrlTest(APITestCase):
    """Le foto arrivano con l'indirizzo RELATIVO (/storage/...), senza dominio.

    In Docker il server Nuxt chiede i dati a http://web:8000: con l'URL assoluto
    le foto uscirebbero http://web:8000/storage/..., che il browser non sa aprire.
    """

    @classmethod
    def setUpTestData(cls):
        # img = solo il NOME del file: per costruire l'URL il file vero non serve
        category = Category.objects.create(name="Sedie", code="SE", img="categories/sedie.jpg")
        Product.objects.create(name="Sedia", description="Prova", category=category, img="products/sedia.png")

    def test_category_list_img_is_relative(self):
        data = self.client.get("/api/categories").json()
        self.assertEqual(data["results"][0]["img"], "/storage/categories/sedie.jpg")

    def test_category_detail_img_is_relative(self):
        # Anche le foto dei prodotti dentro il dettaglio (serializer annidato)
        result = self.client.get("/api/categories/sedie").json()["result"]
        self.assertEqual(result["img"], "/storage/categories/sedie.jpg")
        self.assertEqual(result["products"][0]["img"], "/storage/products/sedia.png")

    def test_product_list_img_is_relative(self):
        data = self.client.get("/api/products").json()
        self.assertEqual(data["results"][0]["img"], "/storage/products/sedia.png")
        
        
class CatalogOrderingTest(APITestCase):
    """Categorie in ordine di creazione, prodotti in ordine di codice."""

    @classmethod
    def setUpTestData(cls):
        cls.chairs = Category.objects.create(name="Sedie", code="SE")
        Category.objects.create(name="Tavoli", code="TA")
        Category.objects.create(name="Luci", code="LU")
        # Creati apposta al contrario: prima 002, poi 001
        Product.objects.create(name="Sedia B", description="Prova", category=cls.chairs, code="SE002")
        Product.objects.create(name="Sedia A", description="Prova", category=cls.chairs, code="SE001")

    def test_categories_keep_their_order_after_edit(self):
        # Come quando il cliente corregge un testo dalla dashboard
        self.chairs.description = "Testo nuovo"
        self.chairs.save()
        response = self.client.get("/api/categories")
        codes = [category["code"] for category in response.data["results"]]
        self.assertEqual(codes, ["SE", "TA", "LU"])

    def test_products_are_sorted_by_code(self):
        response = self.client.get("/api/categories/sedie")
        codes = [product["code"] for product in response.data["result"]["products"]]
        self.assertEqual(codes, ["SE001", "SE002"])