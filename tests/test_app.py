import os
import tempfile
import unittest

from app import app
from db import db, ProductModel


class ProductApiTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        db.init(os.path.join(self.tmp.name, "test.db"))
        db.create_tables([ProductModel])
        self.client = app.test_client()

    def tearDown(self):
        db.close()
        self.tmp.cleanup()

    def add_product(self):
        return self.client.post("/api/products", json={"name": "Eggs", "price": 12})

    def test_list_is_empty(self):
        response = self.client.get("/api/products")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), [])

    def test_create_and_get(self):
        created = self.add_product()
        self.assertEqual(created.status_code, 201)
        product_id = created.get_json()["productId"]
        response = self.client.get(f"/api/products/{product_id}")
        self.assertEqual(response.get_json()["name"], "Eggs")

    def test_update(self):
        product_id = self.add_product().get_json()["productId"]
        self.client.patch(f"/api/products/{product_id}", json={"price": 15})
        response = self.client.get(f"/api/products/{product_id}")
        self.assertEqual(response.get_json()["price"], 15)

    def test_delete(self):
        product_id = self.add_product().get_json()["productId"]
        self.assertEqual(self.client.delete(f"/api/products/{product_id}").status_code, 200)
        self.assertEqual(self.client.get(f"/api/products/{product_id}").status_code, 404)
