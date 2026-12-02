import json,subprocess,time,os,urllib.parse
c=json.load(open('cands.json')); p=json.load(open('picks.json')); credits={}
UA='FestivalQuizBuilder/1.0 (offline team quiz)'
def ok(f):
    if not os.path.exists(f) or os.path.getsize(f)<5000: return False
    with open(f,'rb') as h: return h.read(3)==b'\xff\xd8\xff'
for k,ids in p.items():
    for n,i in enumerate(ids):
        x=c[k][i]; dest=f'../media/{k}-{n+1}.jpg'
        url='https://commons.wikimedia.org/wiki/Special:FilePath/'+urllib.parse.quote(x['title'])+'?width=1280'
        for a in range(6):
            if ok(dest): break
            subprocess.run(['curl','-sL','-A',UA,'-o',dest,url]); 
            if not ok(dest): time.sleep(5*(a+1))
        credits[f'{k}-{n+1}']={'title':x['title'],'artist':x['artist'],'lic':x['lic'],'page':x.get('page')}
        print(k,n+1,'OK' if ok(dest) else 'FAIL',flush=True); time.sleep(1.2)
json.dump(credits,open('credits.json','w'),indent=1,ensure_ascii=False)
