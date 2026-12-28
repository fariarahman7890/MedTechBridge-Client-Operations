import tempfile,unittest
from pathlib import Path
from app.domain import deadline,overdue,match
from app.data import seed,CATALOG
from app.store import Store,Conflict,NotFound
class OperationsTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.db=Path(self.tmp.name)/"data.db"
        seed(self.db,now="2026-01-10T12:00:00+00:00");self.store=Store(self.db)
    def tearDown(self): self.tmp.cleanup()
    def test_seed_reconciliation(self):
        m=self.store.metrics()
        self.assertEqual(m["clients"],36);self.assertEqual(m["tickets"],72)
        self.assertEqual(sum(m["by_state"].values()),72);self.assertEqual(sum(m["by_region"].values()),72)
    def test_lifecycle_and_audit(self):
        t=self.store.create(dict(client_id="C001",title="Sandbox test",category="integration",impact="operations_blocked",owner="Support"))
        self.assertEqual(t["priority"],"urgent");self.assertEqual(t["due_at"],deadline(t["created_at"],"urgent"))
        self.assertEqual(self.store.transition(t["id"],"in_progress",1,"Team")["version"],2)
        with self.assertRaises(Conflict): self.store.transition(t["id"],"resolved",1,"Team")
        with self.assertRaises(Conflict): self.store.transition(t["id"],"open",2,"Team")
        self.store.transition(t["id"],"resolved",2,"Team")
        self.assertEqual(len(self.store.history(t["id"])),3)
    def test_client_foreign_key(self):
        with self.assertRaises(NotFound):
            self.store.create(dict(client_id="missing",title="Test",category="software",impact="routine",owner="Support"))
    def test_sla(self):
        t={"state":"open","due_at":"2026-01-01T12:00:00+00:00"}
        self.assertTrue(overdue(t,"2026-01-01T12:01:00+00:00"));self.assertFalse(overdue(dict(t,state="resolved"),"2026-01-01T12:01:00+00:00"))
    def test_matching_constraints(self):
        req=dict(deployment="cloud",language="English",budget=8000,features=["api","audit"])
        out=match(req,CATALOG)
        self.assertEqual(out[0]["id"],"P01");self.assertTrue(out[0]["eligible"])
        self.assertFalse(any(x["eligible"] for x in match(dict(req,budget=10),CATALOG)))
    def test_api(self):
        from fastapi.testclient import TestClient
        from app import api
        old=api.DB;api.DB=self.db
        try:
            with TestClient(api.app) as c:
                self.assertEqual(c.get("/metrics").json()["clients"],36);self.assertEqual(c.get("/").status_code,200)
                t=c.post("/tickets",json=dict(client_id="C001",title="Sandbox API",category="integration",impact="routine"))
                self.assertEqual(t.status_code,201);tid=t.json()["id"]
                self.assertEqual(c.post(f"/tickets/{tid}/transition",json={"state":"resolved","version":1}).status_code,409)
                self.assertEqual(c.post(f"/tickets/{tid}/transition",json={"state":"in_progress","version":1}).status_code,200)
                self.assertEqual(c.post("/match",json={"deployment":"cloud","language":"English","budget":8000,"features":["api","audit"]}).json()[0]["id"],"P01")
        finally: api.DB=old
