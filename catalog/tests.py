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


class ProductPaginationTests(APITestCase):
    def setUp(self):
        category = Category.objects.create(name="iPhone")
        for i in range(11):
            # Создаём 11 объектов (включая объекты с одинаковым названием)
            Product.objects.create(
                name="iPhone 16" if i < 5 else f"MacBook Air {i}",
                category=category,
                price="999.00",
                refurbished=False,
                storage_gb=256,
                archived=False,
            )

    def test_products_pagination_10_per_page_and_stable_order(self):
        page1 = self.client.get("/api/products/")
        self.assertEqual(page1.status_code, 200)
        self.assertEqual(page1.data["count"], 11)
        self.assertEqual(len(page1.data["results"]), 10)
        self.assertIsNotNone(page1.data["next"])

        page2 = self.client.get("/api/products/?page=2")
        self.assertEqual(page2.status_code, 200)
        self.assertEqual(len(page2.data["results"]), 1)
        self.assertIsNone(page2.data["next"])

        # Проверяем, что все 11 объектов уникальны и ни один id не потерялся
        ids_page1 = {item["id"] for item in page1.data["results"]}
        ids_page2 = {item["id"] for item in page2.data["results"]}
        self.assertEqual(len(ids_page1 | ids_page2), 11)


    def test_accessory_compatible_with_two_products_edge_case(self):
        product_a = Product.objects.create(
            name="iPhone A", category=self.category, price="800.00", storage_gb=128
        )
        product_b = Product.objects.create(
            name="iPhone B", category=self.category, price="900.00", storage_gb=256
        )
        product_c = Product.objects.create(
            name="iPhone C", category=self.category, price="1000.00", storage_gb=512
        )

        accessory = Accessory.objects.create(name="Универсальный кабель")
        accessory.products.add(product_a, product_b)

        self.client.force_authenticate(user=self.user1)

        res_a = self.client.post("/api/selections/", {"product": product_a.pk, "accessory": accessory.pk}, format="json")
        res_b = self.client.post("/api/selections/", {"product": product_b.pk, "accessory": accessory.pk}, format="json")
        res_c = self.client.post("/api/selections/", {"product": product_c.pk, "accessory": accessory.pk}, format="json")

        self.assertEqual(res_a.status_code, 201)
        self.assertEqual(res_b.status_code, 201)
        self.assertEqual(res_c.status_code, 400)
        self.assertEqual(Selection.objects.count(), 2)

    def test_duplicate_selection_returns_400(self):
        self.client.force_authenticate(user=self.user1)
        payload = {"product": self.product.pk, "accessory": self.compatible_accessory.pk}

        first = self.client.post("/api/selections/", payload, format="json")
        second = self.client.post("/api/selections/", payload, format="json")

        self.assertEqual(first.status_code, 201)
        self.assertEqual(second.status_code, 400)
        self.assertEqual(Selection.objects.count(), 1)

