import json
from pathlib import Path
import pandas as pd
import requests
from dotenv import dotenv_values
out=Path(__file__).parent
s=requests.Session()
s.headers["X-API-Key"]=dotenv_values(".env")["FUNDFLOW_API_KEY"]
d=pd.read_csv(out/"observations.csv")
top=pd.read_csv(out/"top20.csv").head(5)
sel=json.loads((out/"selections.json").read_text(encoding="utf8"))
ui=s.get("http://127.0.0.1:8000/api/v1/market/history?limit=312").json()["rows"]
usable={(i["category"],i["date"]) for i in ui}
results={}
def explain(c,day,method):
    key=c+"|"+day
    entry=results.setdefault(key,{"selectable":(c,day) in usable})
    if method not in entry:
        r=s.post("http://127.0.0.1:8000/api/v1/lab/predict",json={"category":c,"date":day,"explain":method},timeout=120)
        r.raise_for_status();v=r.json();e=v["explanation"]
        if method=="shap" and e["available"]:
            e["residual"]=e["baseline"]+sum(i["value"] for i in e["contributions"])-v["predicted_net_flow_ratio_pct"]
        entry[method]=e
    return entry[method]
for t in list(top.itertuples())+list(pd.DataFrame([r for r in [sel["exceptionnelle"],sel["régression"],sel["sortie"]] if r]).itertuples()):
    for method in ("shap","lime"): explain(t.category,t.date,method)
for t in d.sort_values(["category","date"]).itertuples():
    if any(v.get("lime",{}).get("fidelity",-1)>=.70 and v["selectable"] for v in results.values()):break
    if (t.category,t.date) in usable: explain(t.category,t.date,"lime")
with_lime=[(v["lime"]["fidelity"],key) for key,v in results.items() if v["selectable"] and v.get("lime",{}).get("available")]
if with_lime:
    best=max(with_lime);explain(*best[1].split("|"),"shap");print("Best LIME",best)
(out/"explications.json").write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding="utf8")
print("XAI",len(results),"selectable test",sum((r.category,r.date) in usable for r in d.itertuples()))

