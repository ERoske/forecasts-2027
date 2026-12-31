"""Weekly scorekeeper for the 1,000 locked forecasts. Reads outcomes, keeps history, redraws one page. No AI, no keys."""
import json,hashlib,html,os,sys,datetime as dt,urllib.request,urllib.error,traceback
H=os.path.dirname(os.path.abspath(__file__));os.chdir(H);sys.path.insert(0,H)
import settle
OUT=os.environ.get("FORECAST_OUT") or H   # where the page goes; the default is this folder
PAGE=os.environ.get("FORECAST_PAGE") or "index.html"
REPO="https://github.com/ERoske/forecasts-2027"
SHA="8e76ecd93922ae1bac79f54f4929885b26455d373a8481f0061afd3fe3e5c650"
e=html.escape
def upgrade():
    """Swap each 'pending' time stamp for its final Bitcoin proof once the calendar has it."""
    for i in range(3):
        f=f"forecasts_2027_locked.json.{i}.ots"
        b=open(f,"rb").read();h=65;msg=b[33:65];p=h
        if b"\x05\x88\x96\x0d\x73\xd7\x19\x01" in b: continue
        try:
            while True:
                t=b[p]
                if t in(0xf0,0xf1): n=b[p+1];a=b[p+2:p+2+n];msg=msg+a if t==0xf0 else a+msg;p+=2+n
                elif t==8: msg=hashlib.sha256(msg).digest();p+=1
                elif t==0: n=b[p+9];pl=b[p+10:p+10+n];uri=pl[1:1+pl[0]].decode();break
                else: raise ValueError(hex(t))
            r=urllib.request.urlopen(urllib.request.Request(uri+"/timestamp/"+msg.hex(),headers={"User-Agent":"research-script/1.0","Accept":"application/vnd.opentimestamps.v1"}),timeout=20).read()
            if b"\x05\x88\x96\x0d\x73\xd7\x19\x01" in r:
                for d in{H,OUT}: open(os.path.join(d,f),"wb").write(b[:p]+r)
                print("stamp",i,"final")
        except urllib.error.HTTPError as x: print("stamp",i,"still pending",x.code)
        except Exception as x: print("stamp",i,x)
def main(live=True,fake=None):
    raw=open("forecasts_2027_locked.json","rb").read();assert hashlib.sha256(raw).hexdigest()==SHA,"locked file has changed"
    D=json.loads(raw);F=D["forecasts"];today=dt.date.today().isoformat()
    S=json.load(open("results.json",encoding="utf8")) if os.path.exists("results.json") and fake is None else {}
    if fake is not None: S=fake
    elif live:
        todo=[x for x in F if S.get(x["source"]+"|"+x["id"],{}).get("v") is None]
        for k,v in settle.settle([(x["source"],x["id"]) for x in todo]).items():
            if v is not None: S[k]=dict(v=v,seen=today)
        json.dump(S,open("results.json.tmp","w"));os.replace("results.json.tmp","results.json")
    for x in F:
        r=S.get(x["source"]+"|"+x["id"]);x["y"]=r["v"] if r else None;x["seen"]=r["seen"] if r else ""
    done=[x for x in F if isinstance(x["y"],(int,float))];void=[x for x in F if x["y"]=="void"];real=[x for x in done if x["source"]!="Manifold"];play=[x for x in done if x["source"]=="Manifold"]
    B=lambda s,k:sum((x[k]-x["y"])**2 for x in s)/len(s) if s else None
    fm=lambda v:"–" if v is None else f"{v:.4f}"
    def lead(s):
        if not s: return "nothing settled yet"
        a,b=B(s,"mine"),B(s,"market");return "level" if abs(a-b)<5e-5 else ("the forecasts lead" if a<b else "the market leads")
    miss=lambda x:isinstance(x["y"],(int,float)) and abs(x["mine"]-x["y"])>.5
    nm=sum(map(miss,F));diff=[x for x in F if x["mine"]!=x["market"]];dd=[x for x in done if x["mine"]!=x["market"]]
    better=sum(abs(x["mine"]-x["y"])<abs(x["market"]-x["y"]) for x in dd)
    pc=lambda p:f"{p*100:.1f}".rstrip("0").rstrip(".")+"%"
    why=lambda x:"a judgment call on the question and its rules" if x["reason"].startswith("play-money") and x["source"]!="Manifold" else x["reason"].replace("my read of","a judgment call on").replace("my read","a judgment call").replace("I took","taking").replace("I checked","checked")
    pair=lambda s:f'{fm(B(s,"mine"))} vs {fm(B(s,"market"))}' if s else "no score yet"
    def row(x):
        y=x["y"];st="open" if y is None else "void" if y=="void" else "Yes" if y==1 else "No" if y==0 else pc(y)
        c=" ".join(["d" if x["mine"]!=x["market"] else "s","o" if y is None else "v" if y=="void" else "r","m" if miss(x) else "", "p" if x["source"]=="Manifold" else "k"])
        return f'<tr class="{c}"><td class=n>{x["n"]}<td><a href="{e(x["url"],True)}">{e(x["question"])}</a><small>{x["source"]} · ends {x["ends"]}{" · "+e(why(x)) if x["mine"]!=x["market"] else ""}</small><td class=n>{pc(x["market"])}<td class=n><b>{pc(x["mine"])}</b><td class=n>{st}</tr>'
    HEAD="<tr><th class=n>#<th>Question<th class=n>Market<th class=n>Forecast<th class=n>Result</tr>"
    big=sorted(diff,key=lambda x:-abs(x["mine"]-x["market"]))
    bigR=[x for x in big if x["source"]!="Manifold"][:12];bigP=[x for x in big if x["source"]=="Manifold"][:12]
    if not done: verdict="Nothing has settled yet, so there is no score."
    else: verdict=f"{len(done)} of 1,000 settled. All questions: {lead(done)}. Real money only: {lead(real)}."
    page=f"""<!DOCTYPE html><html lang=en><head><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>1,000 forecasts for 2027</title><style>
:root{{--bg:#fbfaf8;--fg:#1f1d1b;--mut:#6b665f;--line:#e2ddd5;--card:#fff;--acc:#7a1f2b;--bad:#a3261c}}@media(prefers-color-scheme:dark){{:root{{--bg:#171615;--fg:#ece8e2;--mut:#a39c92;--line:#35312d;--card:#201e1c;--acc:#e39aa3;--bad:#ff9d90}}}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--fg);font:16px/1.55 system-ui,Segoe UI,sans-serif}}main{{max-width:980px;margin:auto;padding:32px 16px 80px}}h1{{font-size:30px;line-height:1.2;margin:0 0 8px}}h2{{font-size:20px;margin:40px 0 8px}}p{{max-width:70ch}}a{{color:inherit;text-decoration-color:var(--acc);text-underline-offset:3px}}
.lead{{font-size:19px}}.t{{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px;margin:20px 0}}.t div{{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:12px 14px}}.t b{{display:block;font-size:24px;font-variant-numeric:tabular-nums}}.t span{{color:var(--mut);font-size:14px}}
.w{{overflow-x:auto}}table{{border-collapse:collapse;width:100%;font-size:15px}}td,th{{border-bottom:1px solid var(--line);padding:8px 10px 8px 0;text-align:left;vertical-align:top}}th{{color:var(--mut);font-weight:600;font-size:13px}}.n{{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums;padding-left:10px}}td small{{display:block;color:var(--mut);font-size:13px}}tr.m td:last-child{{color:var(--bad);font-weight:700}}
.f{{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0;align-items:center}}input,select{{font:inherit;padding:8px 10px;border:1px solid var(--line);border-radius:6px;background:var(--card);color:var(--fg)}}input{{flex:1 1 240px}}code{{font-size:13px;overflow-wrap:anywhere}}li{{margin:4px 0;max-width:70ch}}</style></head><body><main>
<h1>1,000 forecasts for 2027</h1><p class=lead>{verdict}</p>
<p>Can an AI out-predict the prediction markets? These 1,000 forecasts were locked on December 31, 2026 at 1:02 AM Central, before the year began. Each one sits next to the price a market had at the time. The goal is to be more accurate than the markets by the end of 2027. Nobody is betting on any of this.</p><p>Edward Roske, a data scientist, directed the project and used Claude, an AI, to make the forecasts.</p>
<div class=t><div><b>{len(done)}</b><span>settled, {len(F)-len(done)-len(void):,} open, {len(void)} voided</span></div><div><b>{pair(done)}</b><span>forecasts vs market, all questions</span></div><div><b>{pair(real)}</b><span>forecasts vs market, real money only ({len(real)})</span></div><div><b>{nm}</b><span>misses: the forecast leaned the wrong way</span></div></div>
<p>The two scores are error scores (Brier scores), so lower is better. To win, the forecasts need the lower score on all settled questions and also on the real-money ones alone. {f"Where a forecast disagreed with the market and the answer is in, the forecast was closer {better} times out of {len(dd)}." if dd else ""}</p>
<h2>The chances of winning</h2><p>About 1 in 4. On {1000-len(diff)} of the 1,000 there was no better number than the market's, so the forecast copies its price, and those can't help or hurt. Everything rides on the {len(diff)} that disagree. {sum(x["source"]=="Manifold" for x in diff)} of those are on Manifold, which uses play money and is easier to beat, and that is why the real-money score is tracked separately. If the truth sits halfway between the forecasts and the markets, both tests are passed 32% of the time. If the markets are right, 1%.</p>
<h2>What was tested first</h2><ul><li>Adjusting market prices with a formula learned on 2025 and tried on 2026 gained nothing. Markets are well tuned overall.</li><li>Dramatic events priced at 3 to 10% came true far less often than priced, in both 2025 and 2026. Those were marked down.</li><li>Product launches with a deadline were overpriced in both years. Those were marked down too.</li><li>Leaders leaving office were not overpriced, so those only moved for a specific reason.</li></ul>
<h2>Biggest disagreements with real-money markets</h2><div class=w><table>{HEAD}{"".join(map(row,bigR))}</table></div>
<h2>Biggest disagreements with the play-money market</h2><div class=w><table>{HEAD}{"".join(map(row,bigP))}</table></div>
<h2>All 1,000</h2><div class=f><input id=q type=search placeholder="Search the questions" aria-label="Search the questions"><select id=s aria-label="Show"><option value="">Everything</option><option value=d>Where the forecast disagrees</option><option value=r>Settled</option><option value=m>Misses</option><option value=o>Still open</option><option value=k>Real money</option><option value=p>Play money</option></select><span id=c></span></div>
<div class=w><table id=a>{HEAD}{"".join(map(row,F))}</table></div>
<h2>The rules</h2><ul>{"".join("<li>"+e(r)+"</li>" for r in D["rules"])}<li>Left out on purpose: deaths, crypto prices, stock and commodity prices, and personal questions about the people who wrote them. A few close to those lines slipped through (SpaceX's share price, the Korean stock index, two crypto tokens, some company revenue). They stay in because the list was already fixed.</li></ul>
<h2>Proof of the date</h2><p>The <a href="forecasts_2027_locked.json">locked file</a> has this fingerprint, which was sent to three public time-stamping services minutes after locking (<a href="forecasts_2027_locked.json.0.ots">proof file</a>). If one digit of any forecast changed, the fingerprint would no longer match.</p><p><code>{SHA}</code></p>
<p>This page updates itself every Sunday. The code and every past version are <a href="{REPO}">on GitHub</a>. Last update: {dt.datetime.now().strftime("%B %d, %Y, %I:%M %p").replace(" 0"," ")}.</p></main>
<script>const q=document.getElementById('q'),s=document.getElementById('s'),R=[...document.querySelectorAll('#a tr')].slice(1),c=document.getElementById('c');function f(){{let n=0,t=q.value.toLowerCase();for(const r of R){{const k=(!s.value||r.classList.contains(s.value))&&(!t||r.textContent.toLowerCase().includes(t));r.hidden=!k;n+=k}}c.textContent=n+' shown'}}q.oninput=s.onchange=f;f()</script></body></html>"""
    o=os.path.join(OUT,PAGE) if fake is None else "test_page.html"
    open(o+".tmp","w",encoding="utf8").write(page);os.replace(o+".tmp",o)
    if fake is None and os.path.exists("README.md"):
        t=open("README.md",encoding="utf8").read();a,b="<!--score-->","<!--/score-->"
        line=f"**{verdict}** Error scores (lower is better): all questions {pair(done)}, real money only {pair(real)}. Misses so far: {nm}. Updated {today}."
        open("README.md","w",encoding="utf8",newline="\n").write(t[:t.index(a)+len(a)]+"\n"+line+"\n"+t[t.index(b):])
    print(dt.datetime.now().isoformat(timespec="seconds"),verdict,"misses",nm,"void",len(void));return done
if __name__=="__main__":
    if sys.stdout is None or "--log" in sys.argv: sys.stdout=sys.stderr=open("score.log","a",encoding="utf8")
    try: upgrade();main()
    except Exception: traceback.print_exc();sys.exit(1)
