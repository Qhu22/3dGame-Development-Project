import json,os,sys,urllib.request,urllib.parse
S=os.environ['VSCRATCH']; R=json.load(open(S+'/review/partial.json',encoding='utf-8'))
tab=None
for v in R:
    if isinstance(v,dict) and v.get('table','').count('\n')>55 and '하프나르피외르뒤르' in v['table']: tab=v['table']
rows=[]
for l in tab.splitlines():
    c=[x.strip() for x in l.split('|')]
    if len(c)>=8 and c[0] in('1','2'): rows.append(dict(tier=int(c[0]),sea=c[1],name=c[2],lat=float(c[3]),lon=float(c[4]),owner=c[5],goods=c[6],check=c[7]))
print(len(rows),'from review;',sum(r['tier']==1 for r in rows),'tier 1')
json.dump(rows,open(S+'/map/ports60.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
T='Porto|Málaga|Cartagena, Spain|Saint-Malo|Calais|Plymouth|Southampton|Newcastle upon Tyne|Cork (city)|Aberdeen|Trondheim|Oslo|Tórshavn|Vardø (town)|Königsberg|Szczecin|Turku|Livorno|Bari|Split, Croatia|Piraeus|Antalya|Jaffa|Benghazi|Varna, Bulgaria|Azov|Béjaïa|Ajaccio'.split('|')
out={}
for i in range(0,len(T),14):
    u='https://en.wikipedia.org/w/api.php?'+urllib.parse.urlencode({'action':'query','prop':'coordinates','titles':'|'.join(T[i:i+14]),'format':'json','redirects':1,'colimit':50})
    j=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'game-dev-setup-script/1.0'}),timeout=25))
    for p in j['query']['pages'].values():
        co=p.get('coordinates'); out[p['title']]=(co[0]['lat'],co[0]['lon']) if co else None
print(json.dumps(out,ensure_ascii=False)); json.dump(out,open(S+'/map/extra_coords.json','w',encoding='utf-8'),ensure_ascii=False)
