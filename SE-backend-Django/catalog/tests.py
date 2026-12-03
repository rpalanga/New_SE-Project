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
        first = Product.objects.create(name="Sedia A", description="Prova", category=self.category)
        second = Product.objects.create(name="Sedia B", description="Prova", category=self.category)
        # assertEqual(valore_ottenuto, valore_atteso)
        self.assertEqual(first.code, "SE001")
        self.assertEqual(second.code, "SE002")
        
    def test_code_continues_after_soft_delete(self):
        first = Product.objects.create(name="Sedia A", description="Prova", category=self.category)
        # assertEqual(valore_ottenuto, valore_atteso)
        first.delete()
        second = Product.objects.create(name="Sedia B", description="Prova", category=self.category)
        self.assertEqual(second.code, "SE002")
        
class SoftDeleteTests(APITestCase):
    """Un prodotto eliminato sparisce da objects e dall'API, ma resta in all_objects."""

    @classmethod
    def setUpTestData(cls):
        cls.category = Category.objects.create(name="Sedie", code="SE")
        
    def setUp(self):
        # PRIMA di ogni test: uno visibile e uno eliminato, così controlliamo entrambi i casi
        self.visible = Product.objects.create(name="Sedia visibile", description="Prova", category=self.category)
        self.deleted = Product.objects.create(name="Sedia eliminata", description="Prova", category=self.category)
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
        #list comprehension con "for": i codici di tutti i prodotti restituiti
        codes = [product["code"] for product in response.json()["results"]]
        self.assertIn(self.visible.code, codes)
        self.assertNotIn(self.deleted.code, codes)
        
class CategoryApiTest(APITestCase):
    """L'Api delle categorie risponde e contiene la traduzione inglese """
    
    @classmethod
    def setUpTestData(cls):
        Category.objects.create(name="Sedie", name_en="Chairs", code="SE")
        
    def test_list_contains_name_en(self):
        #URL SENZA barra finale: è cosi in catalog/urls.py (nuxt chiamerà api/categories)
        response = self.client.get("/api/categories")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data["success"])
        self.assertEqual(data["results"][0]["name_en"], "Chairs")
            
