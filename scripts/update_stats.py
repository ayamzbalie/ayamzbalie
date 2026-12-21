import json, os, re, time, urllib.request, urllib.parse
from datetime import date, timedelta
USER="ayamzbalie"; TOKEN=os.environ.get("GITHUB_TOKEN","")
COLORS={"HTML":"#e34c26","JavaScript":"#f1e05a","CSS":"#663399","Python":"#3572A5","Dockerfile":"#384d54","TypeScript":"#3178c6","Rust":"#dea584","Go":"#00add8","Shell":"#89e051","Lua":"#000080","Java":"#b07219","Kotlin":"#a97bff","Dart":"#00b4ab","PHP":"#4f5d95"}
def api(path):
    req=urllib.request.Request("https://api.github.com"+path,headers={"Accept":"application/vnd.github+json","Authorization":f"Bearer {TOKEN}","User-Agent":"ayam-stats"})
    with urllib.request.urlopen(req) as r: return json.load(r)
def search(q):
    return api("/search/issues?q="+urllib.parse.quote(q))["total_count"]
repos=[]; page=1
while True:
    batch=api(f"/users/{USER}/repos?per_page=100&page={page}&type=owner")
    if not batch: break
    repos+=batch; page+=1
stars=sum(r["stargazers_count"] for r in repos if not r["fork"])
since=(date.today()-timedelta(days=365)).isoformat()
commits=api("/search/commits?q="+urllib.parse.quote(f"author:{USER} author-date:>={since}"))["total_count"]
prs=search(f"author:{USER} type:pr")
issues=search(f"author:{USER} type:issue")
# contributed: distinct repos (not own) with PRs last year
data=api("/search/issues?q="+urllib.parse.quote(f"author:{USER} type:pr created:>={since}")+"&per_page=100")
contrib=len({i["repository_url"] for i in data["items"] if f"/{USER}/" not in i["repository_url"]})
langs={}
for r in repos:
    if r["fork"]: continue
    for k,v in api(f"/repos/{USER}/{r['name']}/languages").items(): langs[k]=langs.get(k,0)+v
total=sum(langs.values()) or 1
top=sorted(langs.items(),key=lambda x:-x[1])[:6]
grade="C"
score=commits+prs*10+issues*5+stars*20
if score>1000: grade="A"
elif score>500: grade="B+"
elif score>250: grade="B"
elif score>120: grade="C+"
stats=f'''<svg xmlns="http://www.w3.org/2000/svg" width="420" height="200" viewBox="0 0 420 200">
<rect width="420" height="200" rx="10" fill="#FFD60A"/>
<g font-family="Segoe UI, Ubuntu, sans-serif">
<text x="25" y="38" font-size="18" font-weight="700" fill="#0F2A43">ayamzbalie's GitHub Stats</text>
<g font-size="14" fill="#141414">
<text x="25" y="72">Total Stars Earned:</text><text x="230" y="72" font-weight="700">{stars}</text>
<text x="25" y="97">Total Commits (last year):</text><text x="230" y="97" font-weight="700">{commits}</text>
<text x="25" y="122">Total PRs:</text><text x="230" y="122" font-weight="700">{prs}</text>
<text x="25" y="147">Total Issues:</text><text x="230" y="147" font-weight="700">{issues}</text>
<text x="25" y="172">Contributed to (last year):</text><text x="230" y="172" font-weight="700">{contrib}</text>
</g>
<circle cx="345" cy="115" r="42" fill="none" stroke="#FF8A00" stroke-width="6" stroke-opacity="0.35"/>
<text x="345" y="128" font-size="34" font-weight="800" fill="#141414" text-anchor="middle">{grade}</text>
</g></svg>
'''
bar=""; x=25
for name,val in top:
    w=370*val/total
    bar+=f'<rect x="{x:.1f}" y="55" width="{w:.1f}" height="10" fill="{COLORS.get(name,"#8b949e")}"/>'
    x+=w
items=""
for i,(name,val) in enumerate(top):
    cx=32 if i%2==0 else 227; tx=46 if i%2==0 else 241; y=92+(i//2)*30
    items+=f'<circle cx="{cx}" cy="{y}" r="6" fill="{COLORS.get(name,"#8b949e")}"/><text x="{tx}" y="{y+5}">{name} {val/total*100:.2f}%</text>\n'
langs_svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="420" height="200" viewBox="0 0 420 200">
<rect width="420" height="200" rx="10" fill="#0F2A43"/>
<g font-family="Segoe UI, Ubuntu, sans-serif">
<text x="25" y="38" font-size="18" font-weight="700" fill="#FFD60A">Most Used Languages</text>
<rect x="25" y="55" width="370" height="10" rx="5" fill="#2a4a6b"/>
{bar}
<g font-size="14" fill="#FFF7D6">
{items}</g></g></svg>
'''
open("stats.svg","w").write(stats); open("langs.svg","w").write(langs_svg)
# Bump cache-busting query in README so GitHub Camo fetches fresh cards
ts=int(time.time()); readme=open("README.md").read()
readme=re.sub(r"(stats\.svg)(\?v=\d+)?", rf"\1?v={ts}", readme)
readme=re.sub(r"(langs\.svg)(\?v=\d+)?", rf"\1?v={ts}", readme)
open("README.md","w").write(readme)
print(stars,commits,prs,issues,contrib,top)
