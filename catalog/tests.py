from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from .models import Accessory, Category, Product, Selection

User = get_user_model()


class SelectionAPITests(APITestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(username="user1", password="password123")
        self.user2 = User.objects.create_user(username="user2", password="password123")

        self.category = Category.objects.create(name="iPhone")

        self.product = Product.objects.create(
            name="iPhone 16",
            category=self.category,
            price="999.00",
            refurbished=False,
            storage_gb=128,
            archived=False,
        )
        self.archived_product = Product.objects.create(
            name="iPhone 12",
            category=self.category,
            price="499.00",
            refurbished=False,
            storage_gb=64,
            archived=True,
        )

        self.compatible_accessory = Accessory.objects.create(name="Чехол MagSafe")
        self.compatible_accessory.products.add(self.product)

        self.incompatible_accessory = Accessory.objects.create(name="Ремешок Apple Watch")

    def test_authenticated_user_can_create_valid_selection(self):
        self.client.force_authenticate(user=self.user1)
        payload = {
            "product": self.product.pk,
            "accessory": self.compatible_accessory.pk,
        }
        response = self.client.post("/api/selections/", payload, format="json")

        self.assertEqual(response.status_code, 201)
        self.assertEqual(Selection.objects.count(), 1)
        self.assertEqual(Selection.objects.get().owner, self.user1)

    def test_business_rule_violation_returns_400_and_keeps_db_unchanged(self):
        self.client.force_authenticate(user=self.user1)

        # Сначала создаём одну корректную запись
        valid_payload = {
            "product": self.product.pk,
            "accessory": self.compatible_accessory.pk,
        }
        ok = self.client.post("/api/selections/", valid_payload, format="json")
        self.assertEqual(ok.status_code, 201)

        # 1. Попытка добавить архивное устройство -> 400
        archived_payload = {
            "product": self.archived_product.pk,
            "accessory": self.compatible_accessory.pk,
        }
        bad_archived = self.client.post("/api/selections/", archived_payload, format="json")
        self.assertEqual(bad_archived.status_code, 400)
        self.assertIn("product", bad_archived.data)

        # 2. Попытка добавить несовместимый аксессуар -> 400
        incompatible_payload = {
            "product": self.product.pk,
            "accessory": self.incompatible_accessory.pk,
        }
        bad_accessory = self.client.post("/api/selections/", incompatible_payload, format="json")
        self.assertEqual(bad_accessory.status_code, 400)
        self.assertIn("accessory", bad_accessory.data)

        # В базе осталась только первая корректная запись
        self.assertEqual(Selection.objects.count(), 1)
        self.assertEqual(Selection.objects.get().product, self.product)

    def test_anonymous_post_returns_403_and_keeps_db_unchanged(self):
        payload = {
            "product": self.product.pk,
            "accessory": self.compatible_accessory.pk,
        }
        response = self.client.post("/api/selections/", payload, format="json")

        self.assertEqual(response.status_code, 403)
        self.assertEqual(Selection.objects.count(), 0)

    def test_user_sees_only_own_selections(self):
        sel1 = Selection.objects.create(
            product=self.product,
            accessory=self.compatible_accessory,
            owner=self.user1,
        )
        Selection.objects.create(
            product=self.product,
            accessory=self.compatible_accessory,
            owner=self.user2,
        )

        self.client.force_authenticate(user=self.user1)
        response = self.client.get("/api/selections/")

        self.assertEqual(response.status_code, 200)
        results = response.data["results"] if "results" in response.data else response.data
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["id"], sel1.id)
        self.assertEqual(Selection.objects.count(), 2)
