# usage: python search.py queries.json cands.json
import json,subprocess,time,urllib.parse,re,sys,os
Q=json.load(open(sys.argv[1])); OUT=sys.argv[2]
out=json.load(open(OUT)) if os.path.exists(OUT) else {}
UA='FestivalQuizBuilder/1.0 (offline team quiz)'
def api(params):
    url='https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(params)
    for a in range(5):
        r=subprocess.run(['curl','-s','-A',UA,url],capture_output=True,text=True).stdout
        try: return json.loads(r)
        except: time.sleep(3*(a+1))
    return {}
clean=lambda s:re.sub('<[^>]+>','',s or '').strip()
for key,qs in Q:
    if key in out: continue
    seen={}; 
    for q in qs:
        d=api({'action':'query','format':'json','generator':'search','gsrsearch':f'filetype:bitmap {q}','gsrnamespace':6,'gsrlimit':14,
           'prop':'imageinfo','iiprop':'url|size|extmetadata','iiurlwidth':1280,'iiextmetadatalanguage':'en',
           'iiextmetadatafilter':'Artist|LicenseShortName|DateTimeOriginal'})
        for p in sorted((d.get('query',{}).get('pages',{}) or {}).values(),key=lambda p:p.get('index',99)):
            ii=(p.get('imageinfo') or [{}])[0]; em=ii.get('extmetadata') or {}
            if p['title'] in seen or not p['title'].lower().endswith(('.jpg','.jpeg')): continue
            if ii.get('width',0)<1000 or ii.get('height',0)<600: continue
            seen[p['title']]={'title':p['title'][5:],'thumb':ii.get('thumburl'),'w':ii['width'],'h':ii['height'],
              'page':ii.get('descriptionurl'),'artist':clean((em.get('Artist') or {}).get('value'))[:80],
              'lic':clean((em.get('LicenseShortName') or {}).get('value')),'date':clean((em.get('DateTimeOriginal') or {}).get('value'))[:20]}
        time.sleep(0.3)
    out[key]=list(seen.values())[:18]
    json.dump(out,open(OUT,'w'),indent=1,ensure_ascii=False)
    print(key,len(out[key]),flush=True)
print('DONE')
