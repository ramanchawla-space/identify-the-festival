import json,os
G=json.load(open('festivals.json')); C=json.load(open('credits.json'))
C={k:v for k,v in C.items() if any(k.startswith(q['k']+'-') for q in G)}
t=open('template.html').read()
t=t.replace('/*GAME*/',json.dumps(G,ensure_ascii=False,indent=0)).replace('/*CREDITS*/',json.dumps(C,ensure_ascii=False))
import datetime,hashlib
PHV={f"{q['k']}-{n}":hashlib.md5(open(f"../media/{q['k']}-{n}.jpg",'rb').read()).hexdigest()[:8] for q in G for n in (1,2,3) if os.path.exists(f"../media/{q['k']}-{n}.jpg")}
t=t.replace('/*PHV*/{}',json.dumps(PHV))
t=t.replace('/*VER*/',datetime.datetime.now().strftime('%d %b %Y %H:%M'))
open('../index.html','w').write(t)
miss=[f"{q['k']}-{n}" for q in G for n in (1,2,3) if not os.path.exists(f"../media/{q['k']}-{n}.jpg")]
print('built; missing photos:',miss)
