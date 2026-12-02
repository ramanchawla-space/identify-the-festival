# usage: venv/python sheets.py cands.json outdir key1 key2 ...
import json,subprocess,sys,os,io,time
from PIL import Image,ImageDraw,ImageFont
C=json.load(open(sys.argv[1])); OD=sys.argv[2]; os.makedirs(OD,exist_ok=True)
TD=os.path.join(OD,'th'); os.makedirs(TD,exist_ok=True)
UA='FestivalQuizBuilder/1.0 (offline team quiz)'
def thumb(c,dest):
    try:
        Image.open(dest).verify(); return True
    except Exception: pass
    u=c['thumb'].replace('/1280px-','/330px-').replace('width=1280','width=330')
    for url in (u,c['thumb']):
        subprocess.run(['curl','-sL','-A',UA,'-o',dest,url]); time.sleep(0.5)
        try: Image.open(dest).verify(); return True
        except Exception: pass
    return False
font=ImageFont.load_default(size=22)
for key in sys.argv[3:]:
    cs=C.get(key,[]); W,H=330,230; cols=6; rows=(len(cs)+cols-1)//cols or 1
    sheet=Image.new('RGB',(cols*W,rows*H+30),'white'); d=ImageDraw.Draw(sheet); d.text((5,3),key,fill='red',font=font)
    for i,c in enumerate(cs):
        p=os.path.join(TD,f'{key}-{i}.jpg')
        if not thumb(c,p): continue
        try: im=Image.open(p).convert('RGB'); im.thumbnail((W-6,H-6))
        except Exception: continue
        x,y=(i%cols)*W,(i//cols)*H+30; sheet.paste(im,(x+3,y+3)); d.rectangle([x+3,y+3,x+40,y+30],fill='black'); d.text((x+7,y+5),str(i),fill='yellow',font=font)
    sheet.save(os.path.join(OD,f'{key}.jpg'),quality=70); print(key,flush=True)
