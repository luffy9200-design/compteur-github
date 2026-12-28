import os,json,urllib.request,collections
for m in (11,12):
    r=urllib.request.Request(f"https://api.github.com/users/luffy9200-design/settings/billing/usage?year=2026&month={m}",headers={"Authorization":"Bearer "+os.environ["GH_FACTURATION"],"Accept":"application/vnd.github+json","X-GitHub-Api-Version":"2022-11-28","User-Agent":"compteur-claude"})
    d=json.load(urllib.request.urlopen(r,timeout=60)); s=collections.defaultdict(lambda:[0,0,0,0,set(),0])
    it=d.get("usageItems",[]); print(m,len(it),"champs",sorted(it[0]) if it else "", "autres", [k for k in d if k!="usageItems"])
    for l in it:
        x=s[(l.get("product"),l.get("sku"),l.get("unitType"))]
        for i,k in enumerate(("quantity","grossAmount","discountAmount","netAmount")): x[i]+=float(l.get(k,0) or 0)
        x[4].add(l.get("pricePerUnit"))
        if not float(l.get("grossAmount",0) or 0): x[5]+=float(l.get("quantity",0))
    for k,v in sorted(s.items(),key=str): print("  ",k,"qte %.0f brut %.2f remise %.2f net %.2f"%tuple(v[:4]),"prix",v[4],"qte a brut 0: %.0f"%v[5])
