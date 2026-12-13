"""End-to-end tests via Flask's test client (no server needed)."""

import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import TestingConfig
from recipe_box import create_app


class RecipeBoxTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        config = type("Cfg", (TestingConfig,), {"DATA_DIR": self.tmp})
        self.app = create_app(config_object=config)
        self.client = self.app.test_client()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def register(self, username="daniel", password="correct horse battery"):
        return self.client.post(
            "/auth/register", json={"username": username, "password": password}
        )

    def test_health(self):
        self.assertEqual(self.client.get("/health").get_json(), {"status": "ok"})

    def test_register_login_me_logout(self):
        self.assertEqual(self.register().status_code, 201)
        self.assertEqual(self.client.get("/auth/me").get_json(), {"username": "daniel"})
        self.client.post("/auth/logout")
        self.assertEqual(self.client.get("/auth/me").status_code, 401)
        bad = self.client.post(
            "/auth/login", json={"username": "daniel", "password": "wrong password"}
        )
        self.assertEqual(bad.status_code, 401)
        good = self.client.post(
            "/auth/login",
            json={"username": "daniel", "password": "correct horse battery"},
        )
        self.assertEqual(good.status_code, 200)

    def test_register_validation(self):
        self.assertEqual(self.register(password="short").status_code, 400)
        self.register()
        self.client.post("/auth/logout")
        self.assertEqual(self.register().status_code, 400)  # duplicate username

    def test_recipe_crud_and_ownership(self):
        # Creating requires login.
        self.assertEqual(
            self.client.post("/recipes", json={"title": "Soup"}).status_code, 401
        )
        self.register()
        created = self.client.post(
            "/recipes",
            json={"title": "Pancakes", "ingredients": ["flour", "eggs"]},
        )
        self.assertEqual(created.status_code, 201)
        recipe_id = created.get_json()["id"]

        self.assertEqual(len(self.client.get("/recipes").get_json()["recipes"]), 1)
        self.assertEqual(
            self.client.get(f"/recipes/{recipe_id}").get_json()["title"], "Pancakes"
        )

        updated = self.client.patch(
            f"/recipes/{recipe_id}", json={"title": "Blueberry Pancakes"}
        )
        self.assertEqual(updated.get_json()["title"], "Blueberry Pancakes")

        # A second user cannot modify or delete it.
        self.client.post("/auth/logout")
        self.register(username="other", password="another good password")
        self.assertEqual(
            self.client.patch(f"/recipes/{recipe_id}", json={"title": "Hijack"}).status_code,
            403,
        )
        self.assertEqual(self.client.delete(f"/recipes/{recipe_id}").status_code, 403)

        # The owner can delete it.
        self.client.post("/auth/logout")
        self.client.post(
            "/auth/login",
            json={"username": "daniel", "password": "correct horse battery"},
        )
        self.assertEqual(self.client.delete(f"/recipes/{recipe_id}").status_code, 200)
        self.assertEqual(self.client.get(f"/recipes/{recipe_id}").status_code, 404)


if __name__ == "__main__":
    unittest.main()
