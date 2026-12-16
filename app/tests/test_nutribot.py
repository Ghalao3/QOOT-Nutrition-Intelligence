import gc
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from app import create_app
from app.database import db
from app.services import ai_service, vector_store


class NutriBotTestCase(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.db_path = str(Path(self.temp_dir.name) / "test_nutribot.db")

        self.app = create_app()
        self.app.config["TESTING"] = True
        self.app.config["DATABASE"] = self.db_path
        db.init_db(self.db_path)
        self.client = self.app.test_client()

    def tearDown(self):
        gc.collect()
        self.temp_dir.cleanup()

    def test_conversations_crud_and_persona(self):
        res = self.client.post("/api/conversations", json={"persona": "simple"})
        self.assertEqual(res.status_code, 200)
        conv_id = res.get_json()["conversation_id"]

        res_list = self.client.get("/api/conversations")
        self.assertEqual(res_list.status_code, 200)
        self.assertEqual(len(res_list.get_json()["conversations"]), 1)

        res_rename = self.client.patch(
            f"/api/conversations/{conv_id}",
            json={"title": "اختبار الألياف"}
        )
        self.assertEqual(res_rename.status_code, 200)

        res_persona = self.client.patch(
            f"/api/conversations/{conv_id}/persona",
            json={"persona": "professional"}
        )
        self.assertEqual(res_persona.status_code, 200)

        res_del = self.client.delete(f"/api/conversations/{conv_id}")
        self.assertEqual(res_del.status_code, 200)

    def test_profile_and_memories(self):
        res_put = self.client.put("/api/profile", json={
            "age": 29,
            "conditions": "القولون العصبي",
            "medications": "ميتفورمين"
        })
        self.assertEqual(res_put.status_code, 200)
        self.assertEqual(res_put.get_json()["profile"]["age"], 29)

        res_mem = self.client.post("/api/memories", json={"fact": "حساسية من اللاكتوز"})
        self.assertEqual(res_mem.status_code, 201)
        mem_id = res_mem.get_json()["memory"]["id"]

        res_del = self.client.delete(f"/api/memories/{mem_id}")
        self.assertEqual(res_del.status_code, 200)

    def test_grocery_crud(self):
        res_add = self.client.post("/api/grocery", json={"item_name": "شوفان كامل"})
        self.assertEqual(res_add.status_code, 201)
        items = res_add.get_json()["items"]
        self.assertEqual(len(items), 1)

        item_id = items[0]["id"]
        res_toggle = self.client.patch(f"/api/grocery/{item_id}", json={"is_checked": True})
        self.assertEqual(res_toggle.status_code, 200)

        res_clear = self.client.delete("/api/grocery/checked")
        self.assertEqual(res_clear.status_code, 200)
        self.assertEqual(res_clear.get_json()["removed"], 1)

    def test_vision_rejects_invalid_file(self):
        fake_file = (io.BytesIO(b"<script>bad</script>"), "fake.png", "image/png")
        res = self.client.post(
            "/api/tools/vision",
            data={"mode": "label_scanner", "image": fake_file},
            content_type="multipart/form-data"
        )
        self.assertEqual(res.status_code, 400)

    def test_drug_nutrient_routing_and_threshold(self):
        self.assertEqual(
            ai_service.detect_query_category("كيف يؤثر الطعام على امتصاص الأدوية؟"),
            "drug_nutrient"
        )
        fake_collection = MagicMock()
        fake_collection.query.return_value = {
            "documents": [["near", "far"]],
            "metadatas": [[{"category": "drug_nutrient"}, {"category": "drug_nutrient"}]],
            "distances": [[0.25, 0.70]]
        }
        with patch("app.services.vector_store.get_embedding", return_value=[0.1, 0.2]):
            res = vector_store.search_chunks(
                fake_collection, "drug interaction", category="drug_nutrient", max_distance=0.42
            )
            self.assertEqual(res["documents"][0], ["near"])


if __name__ == "__main__":
    unittest.main()