"""Business-only rules, not clinical or safety triage."""
from datetime import datetime,timedelta,timezone
TRANSITIONS={"open":{"in_progress","closed"},"in_progress":{"waiting_client","resolved"},"waiting_client":{"in_progress","closed"},"resolved":{"closed","in_progress"},"closed":set()}
SLA_HOURS={"urgent":4,"high":12,"normal":48,"low":96}
REGIONS=("East Asia","South Asia","Europe","Middle East","Africa","Americas")
LANGUAGES=("English","Mandarin","Arabic","French","Spanish","Bengali")
def utcnow(): return datetime.now(timezone.utc).isoformat(timespec="seconds")
def deadline(created,priority):
    return (datetime.fromisoformat(created)+timedelta(hours=SLA_HOURS[priority])).isoformat(timespec="seconds")
def priority(impact,category):
    if impact=="operations_blocked": return "urgent"
    if impact=="degraded": return "high"
    return "low" if category=="commercial" else "normal"
def overdue(ticket,now=None):
    return ticket["state"] not in {"closed","resolved"} and datetime.fromisoformat(ticket["due_at"])<datetime.fromisoformat(now or utcnow())
def match(req,catalog):
    required=set(req["features"]); out=[]
    for p in catalog:
        available=set(p["features"]); reasons=[]
        if p["deployment"]!=req["deployment"]: reasons.append("deployment incompatible")
        if req["language"] not in p["languages"]: reasons.append("language unavailable")
        if p["annual_cost"]>req["budget"]: reasons.append("over budget")
        missing=sorted(required-available)
        out.append({"id":p["id"],"name":p["name"],"eligible":not reasons and not missing,"coverage":round(100*len(required&available)/max(1,len(required)),1),"missing_features":missing,"constraints":reasons,"annual_cost":p["annual_cost"]})
    return sorted(out,key=lambda c:(not c["eligible"],-c["coverage"],len(c["constraints"]),c["annual_cost"],c["id"]))
