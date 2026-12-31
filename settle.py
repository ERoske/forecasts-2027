"""Read how each forecast question settled. No keys, no AI, read-only calls to the three markets."""
import json,urllib.request,urllib.error,time
from concurrent.futures import ThreadPoolExecutor
UA={"User-Agent":"research-script/1.0"}
def get(u):
    for i in range(4):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read())
        except urllib.error.HTTPError as e:
            if e.code==404: return None
            time.sleep(2*(i+1))
        except Exception: time.sleep(2*(i+1))
    raise RuntimeError("no answer from "+u[:80])
def chunks(v,n): return [v[i:i+n] for i in range(0,len(v),n)]
def poly(ids):
    out={}
    for flag in("true","false"):
        for m in get("https://gamma-api.polymarket.com/markets?limit=100&closed="+flag+"".join("&id="+i for i in ids)) or []:
            pr=json.loads(m.get("outcomePrices") or "[]")
            done=m.get("closed") and m.get("umaResolutionStatus")=="resolved" and len(pr)==2 and abs(float(pr[0])+float(pr[1])-1)<1e-6
            out[str(m["id"])]=float(pr[0]) if done else None
    return out
def kalshi(ids):
    out={}
    for m in (get("https://api.elections.kalshi.com/trade-api/v2/markets?limit=1000&tickers="+",".join(ids)) or {}).get("markets",[]):
        r=(m.get("result") or "").lower();v=m.get("settlement_value_dollars")
        if m.get("status") not in("finalized","settled"): x=None
        elif r=="yes": x=1.0
        elif r=="no": x=0.0
        elif v not in(None,""): x=float(v)
        else: x="void"
        out[m["ticker"]]=x
    return out
def mani(i):
    m=get("https://api.manifold.markets/v0/market/"+i)
    if m is None: return {i:"void"}
    if not m.get("isResolved"): return {i:None}
    r=m.get("resolution");return {i:1.0 if r=="YES" else 0.0 if r=="NO" else float(m.get("resolutionProbability") or 0) if r=="MKT" else "void"}
def settle(items):
    """items: list of (source,id). Returns {source|id: 0..1, 'void', or None while open}; missing = market not returned."""
    by={s:[i for a,i in items if a==s] for s in("Polymarket","Kalshi","Manifold")};R={}
    with ThreadPoolExecutor(5) as ex:
        for s,jobs in(("Polymarket",ex.map(poly,chunks(by["Polymarket"],40))),("Kalshi",ex.map(kalshi,chunks(by["Kalshi"],40))),("Manifold",ex.map(mani,by["Manifold"]))):
            for d in jobs:
                for k,v in d.items(): R[s+"|"+k]=v
    return R
