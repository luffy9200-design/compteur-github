import os,json,urllib.request,collections
def lire(u,cle=None):
    h={"Accept":"application/vnd.github+json","X-GitHub-Api-Version":"2022-11-28","User-Agent":"compteur-claude"}
    if cle: h["Authorization"]="Bearer "+cle
    return json.load(urllib.request.urlopen(urllib.request.Request("https://api.github.com/"+u,headers=h),timeout=60))
pub={r["name"].lower() for r in lire("users/luffy9200-design/repos?per_page=100&type=owner",os.environ.get("GITHUB_TOKEN"))}
print("publics",sorted(pub))
for m in (11,12):
    s=collections.defaultdict(lambda:[0,0,0,0,"",""])
    for l in lire(f"users/luffy9200-design/settings/billing/usage?year=2026&month={m}",os.environ["GH_FACTURATION"]).get("usageItems",[]):
        if l["product"]!="actions" or l["unitType"]!="Minutes": continue
        n=l["repositoryName"].split("/")[-1].lower()
        x=s[n if n in pub else ("vide" if not n else "prive-"+str(len(n)))]
        for i,k in enumerate(("quantity","grossAmount","discountAmount","netAmount")): x[i]+=float(l.get(k,0) or 0)
        x[4]=min(x[4] or "z",l["date"]);x[5]=max(x[5],l["date"])
    for k,v in sorted(s.items()): print(m,"DEPOT",k,"qte %.1f brut %.3f remise %.3f net %.3f %s %s"%tuple(v))
    j=collections.defaultdict(lambda:[0,0,0])
