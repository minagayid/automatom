"""End-to-end offline demo using a disposable SQLite database."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient


class OfflineApiTests(unittest.TestCase):
    def test_demo_review(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(
            sys, "path", [str(Path(__file__).resolve().parents[1] / "app"), *sys.path]
        ), patch.dict("os.environ", {"AUTOMATOM_AGENT_MODE": "offline"}):
            from services.records import Store
            with patch("services.records.Store", return_value=Store(Path(directory) / "test.db")):
                import main
            with patch.object(main, "records", Store(Path(directory) / "test.db")), TestClient(main.app) as client:
                result = client.post("/demo-runs", json={"intent": "Prepare weekly brief"})
                self.assertEqual(result.status_code, 200)
                url = "/runs/" + result.json()["runUid"]
                record = client.get(url).json()
                self.assertEqual(record["status"], "done")
                self.assertTrue(json.loads(record["result"])["approvalRequired"])
                approved = json.loads(client.post(url + "/approve").json()["result"])
                self.assertFalse(approved["approvalRequired"])
                self.assertFalse(approved["sent"])
