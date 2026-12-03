# usage: python vsearch.py vqueries.json vcands.json
# Finds Creative Commons festival videos on Wikimedia Commons, with their smaller transcodes.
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
for key,qs in Q.items():
    if key in out: continue
    seen={}
    for q in qs:
        d=api({'action':'query','format':'json','generator':'search','gsrsearch':f'filetype:video {q}','gsrnamespace':6,'gsrlimit':15,
               'prop':'videoinfo','viprop':'url|size|mediatype|derivatives|extmetadata','viextmetadatafilter':'Artist|LicenseShortName'})
        for p in (d.get('query',{}).get('pages',{}) or {}).values():
            if p['title'] in seen: continue
            vi=(p.get('videoinfo') or [{}])[0]; em=vi.get('extmetadata') or {}
            dur=vi.get('duration') or 0
            if dur<6 or dur>1200: continue
            ders=[x for x in vi.get('derivatives',[]) if x.get('type','').startswith('video/webm') and x.get('height')]
            best=None
            for x in sorted(ders,key=lambda x:x['height']):
                if x['height']>=480: best=x['src']; break
            seen[p['title']]={'title':p['title'][5:],'url':vi.get('url'),'src':best or vi.get('url'),'w':vi.get('width'),'h':vi.get('height'),'dur':round(dur,1),
              'page':vi.get('descriptionurl'),'artist':clean((em.get('Artist') or {}).get('value'))[:80],'lic':clean((em.get('LicenseShortName') or {}).get('value'))}
        time.sleep(0.3)
    out[key]=list(seen.values())
    json.dump(out,open(OUT,'w'),indent=1,ensure_ascii=False)
    print(key,len(out[key]),flush=True)
print('DONE')
