import argparse,json,tempfile
from pathlib import Path
from app.data import seed,CATALOG
from app.store import Store
from app.domain import match
def main():
    p=argparse.ArgumentParser();p.add_argument("--output",default="output/demo.json");a=p.parse_args()
    ref="2026-01-10T12:00:00+00:00"
    with tempfile.TemporaryDirectory() as d:
        db=Path(d)/"demo.db";seed(db,now=ref);metrics=Store(db).metrics(now=ref)
        req=dict(deployment="cloud",language="English",budget=8000,features=["api","audit"])
        result={"reference_time":ref,"metrics":metrics,"requirement":req,"matches":match(req,CATALOG)}
    path=Path(a.output);path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(result,indent=2)+chr(10));print(json.dumps(metrics,indent=2))
if __name__=="__main__":main()
