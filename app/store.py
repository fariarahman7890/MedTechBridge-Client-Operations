import sqlite3
from contextlib import contextmanager
from uuid import uuid4
from collections import Counter
from app.domain import TRANSITIONS,priority,deadline,overdue,utcnow
class NotFound(Exception): pass
class Conflict(Exception): pass
class Store:
    def __init__(self,path): self.path=path
    @contextmanager
    def connect(self):
        db=sqlite3.connect(self.path,timeout=5);db.row_factory=sqlite3.Row;db.execute("PRAGMA foreign_keys=ON")
        try:
            with db: yield db
        finally: db.close()
    def clients(self):
        with self.connect() as db: return [dict(r) for r in db.execute("SELECT * FROM clients ORDER BY id")]
    def tickets(self,state=None,region=None,now=None):
        with self.connect() as db:
            rows=db.execute("""SELECT t.*,c.name AS client_name,c.region FROM tickets t JOIN clients c ON t.client_id=c.id WHERE (? IS NULL OR t.state=?) AND (? IS NULL OR c.region=?) ORDER BY CASE t.priority WHEN 'urgent' THEN 0 WHEN 'high' THEN 1 WHEN 'normal' THEN 2 ELSE 3 END,t.due_at""",(state,state,region,region))
            return [dict(r,overdue=overdue(r,now)) for r in rows]
    def create(self,req):
        stamp=utcnow();tid="T-"+uuid4().hex[:12];pr=priority(req["impact"],req["category"])
        row=dict(id=tid,client_id=req["client_id"],title=req["title"],category=req["category"],impact=req["impact"],priority=pr,state="open",owner=req["owner"],created_at=stamp,due_at=deadline(stamp,pr),updated_at=stamp,version=1)
        with self.connect() as db:
            if not db.execute("SELECT 1 FROM clients WHERE id=?",(row["client_id"],)).fetchone(): raise NotFound("client not found")
            db.execute("INSERT INTO tickets VALUES (:id,:client_id,:title,:category,:impact,:priority,:state,:owner,:created_at,:due_at,:updated_at,:version)",row)
            db.execute("INSERT INTO events(ticket_id,action,old_state,new_state,actor,created_at) VALUES (?,?,?,?,?,?)",(tid,"create",None,"open","Demo operator",stamp))
        return row
    def transition(self,tid,target,version,actor):
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE");old=db.execute("SELECT * FROM tickets WHERE id=?",(tid,)).fetchone()
            if not old: raise NotFound("ticket not found")
            if old["version"]!=version: raise Conflict("stale ticket version; refresh")
            if target not in TRANSITIONS[old["state"]]: raise Conflict("invalid state transition")
            stamp=utcnow()
            db.execute("UPDATE tickets SET state=?,updated_at=?,version=version+1 WHERE id=?",(target,stamp,tid))
            db.execute("INSERT INTO events(ticket_id,action,old_state,new_state,actor,created_at) VALUES(?,?,?,?,?,?)",(tid,"transition",old["state"],target,actor,stamp))
            return dict(db.execute("SELECT * FROM tickets WHERE id=?",(tid,)).fetchone())
    def history(self,tid):
        with self.connect() as db:
            if not db.execute("SELECT 1 FROM tickets WHERE id=?",(tid,)).fetchone(): raise NotFound("ticket not found")
            return [dict(x) for x in db.execute("SELECT * FROM events WHERE ticket_id=? ORDER BY id",(tid,))]
    def metrics(self,now=None):
        rows=self.tickets(now=now)
        return {"clients":len(self.clients()),"tickets":len(rows),"active":sum(t["state"] not in ("resolved","closed") for t in rows),"overdue":sum(t["overdue"] for t in rows),"by_region":dict(Counter(t["region"] for t in rows)),"by_state":dict(Counter(t["state"] for t in rows))}
