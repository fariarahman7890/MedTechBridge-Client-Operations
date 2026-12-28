import random,sqlite3
from datetime import datetime,timedelta,timezone
from app.domain import REGIONS,LANGUAGES,priority,deadline
CATALOG=[
 {"id":"P01","name":"Connect Hub Cloud","deployment":"cloud","features":["api","audit","export"],"languages":["English","Mandarin","French"],"annual_cost":6500},
 {"id":"P02","name":"Connect Hub Local","deployment":"on_premise","features":["api","audit","export","offline"],"languages":["English","Mandarin","Arabic"],"annual_cost":9600},
 {"id":"P03","name":"FieldDesk Local","deployment":"on_premise","features":["offline","training","export"],"languages":["English","Spanish","Bengali"],"annual_cost":4200},
 {"id":"P04","name":"FieldDesk Cloud","deployment":"cloud","features":["training","export","audit"],"languages":["English","French","Spanish"],"annual_cost":3600},
 {"id":"P05","name":"Partner Portal","deployment":"cloud","features":["api","training","audit","export"],"languages":list(LANGUAGES),"annual_cost":11000},
 {"id":"P06","name":"Documentation Vault","deployment":"on_premise","features":["offline","audit","training"],"languages":["English","French","Mandarin"],"annual_cost":7200}]
SCHEMA="""
CREATE TABLE clients(id TEXT PRIMARY KEY,name TEXT NOT NULL,region TEXT NOT NULL,language TEXT NOT NULL,segment TEXT NOT NULL);
CREATE TABLE tickets(id TEXT PRIMARY KEY,client_id TEXT NOT NULL REFERENCES clients(id),title TEXT NOT NULL,category TEXT NOT NULL,impact TEXT NOT NULL,priority TEXT NOT NULL,state TEXT NOT NULL,owner TEXT,created_at TEXT NOT NULL,due_at TEXT NOT NULL,updated_at TEXT NOT NULL,version INTEGER NOT NULL);
CREATE TABLE events(id INTEGER PRIMARY KEY AUTOINCREMENT,ticket_id TEXT NOT NULL REFERENCES tickets(id),action TEXT NOT NULL,old_state TEXT,new_state TEXT,actor TEXT NOT NULL,created_at TEXT NOT NULL);
CREATE INDEX idx_ticket_state ON tickets(state,priority);
CREATE INDEX idx_ticket_due ON tickets(due_at);
"""
def seed(path,seed=42,now=None):
    rng=random.Random(seed)
    ref=datetime.fromisoformat(now) if now else datetime.now(timezone.utc)
    db=sqlite3.connect(path)
    try:
        db.execute("PRAGMA foreign_keys=ON")
        db.executescript("DROP TABLE IF EXISTS events;DROP TABLE IF EXISTS tickets;DROP TABLE IF EXISTS clients;"+SCHEMA)
        clients=[(f"C{i:03}",f"Demo Partner {i:02}",REGIONS[(i-1)%6],LANGUAGES[(i-1)%6],rng.choice(["Distributor","Integrator","Enterprise"])) for i in range(1,37)]
        db.executemany("INSERT INTO clients VALUES (?,?,?,?,?)",clients)
        topics={"software":"Dashboard configuration","integration":"Sandbox API setup","training":"Product onboarding session","documentation":"Local-language setup guide","commercial":"Software packaging enquiry"}
        for i in range(1,73):
            cat=rng.choice(list(topics));impact=rng.choice(["routine","routine","degraded","operations_blocked"]);pr=priority(impact,cat)
            state=rng.choice(["open","in_progress","waiting_client","resolved","closed"])
            stamp=(ref-timedelta(hours=rng.randint(1,200))).isoformat(timespec="seconds");tid=f"T{i:04}"
            db.execute("INSERT INTO tickets VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",(tid,rng.choice(clients)[0],topics[cat],cat,impact,pr,state,rng.choice(["Support","Sales Engineering","Partner Success"]),stamp,deadline(stamp,pr),stamp,1))
            db.execute("INSERT INTO events(ticket_id,action,old_state,new_state,actor,created_at) VALUES(?,?,?,?,?,?)",(tid,"seed",None,state,"Synthetic generator",stamp))
        db.commit()
    finally: db.close()
