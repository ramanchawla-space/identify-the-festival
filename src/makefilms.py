# Builds the "Step Inside" films from Wikimedia Commons clips.
# usage: python makefilms.py <clip folder> [key ...]
#   films.json  : {key: {"fx": "embers|snow|dust|", "segs": [[clip, start_s, dur_s], ...]}}
#   vcands.json : clip metadata (clip name "<key>-<index>"), used for the credits
# Each clip is read from "<clip>-720.webm" if present, else "<clip>.webm".
# Output: ../media/<key>-film.mp4 (1280x720, H.264 + AAC), and the film block in festivals.json.
import json,subprocess,sys,os,re
CLIPS=sys.argv[1]; ONLY=set(sys.argv[2:])
F=json.load(open('films.json')); V=json.load(open('vcands.json'))
G=json.load(open('festivals.json')); byk={g['k']:g for g in G}
XF=1.0   # crossfade between segments, seconds

def probe(path):
    r=json.loads(subprocess.run(['ffprobe','-v','error','-show_streams','-of','json',path],capture_output=True,text=True,stdin=subprocess.DEVNULL).stdout)
    v=[s for s in r['streams'] if s['codec_type']=='video'][0]
    return int(v['width']),int(v['height']),any(s['codec_type']=='audio' for s in r['streams'])
def cropdetect(path,start):
    out=subprocess.run(['ffmpeg','-nostdin','-ss',str(start+1),'-i',path,'-t','4','-vf','cropdetect=24:2:0','-f','null','-'],capture_output=True,text=True).stderr
    c=re.findall(r'crop=(\d+:\d+:\d+:\d+)',out)
    return max(set(c),key=c.count) if c else None

for key,spec in F.items():
    if ONLY and key not in ONLY: continue
    segs=spec['segs']; ins=[]; fl=[]; durs=[d for _,_,d in segs]; extra=[]
    # one input per segment (in order); silent clips get extra anullsrc inputs appended after them
    for clip,start,dur in segs:
        path=os.path.join(CLIPS,clip+'-720.webm')
        if not os.path.exists(path): path=os.path.join(CLIPS,clip+'.webm')
        ins+=['-ss',str(start),'-t',str(dur),'-i',path]
    for n,(clip,start,dur) in enumerate(segs):
        path=os.path.join(CLIPS,clip+'-720.webm')
        if not os.path.exists(path): path=os.path.join(CLIPS,clip+'.webm')
        w,h,has_a=probe(path); c=cropdetect(path,start)
        if c:
            cw,ch,cx,cy=map(int,c.split(':'))
            if cw*ch>=0.97*w*h: c=None
            else: w,h=cw,ch
        pre=(f'crop={c},' if c else '')+'setsar=1'
        if w/h<1.2:   # upright phone video: sharp clip centred over a blurred, darkened copy of itself
            fl.append(f'[{n}:v]{pre},split[a{n}][b{n}];[a{n}]scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720,boxblur=24:2,eq=brightness=-0.12[bg{n}];'
                      f'[b{n}]scale=-2:720[fg{n}];[bg{n}][fg{n}]overlay=(W-w)/2:0,fps=30,format=yuv420p,settb=AVTB[v{n}]')
        else:
            fl.append(f'[{n}:v]{pre},scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720,fps=30,format=yuv420p,settb=AVTB[v{n}]')
        if has_a:
            fl.append(f'[{n}:a]aresample=48000,aformat=channel_layouts=stereo:sample_fmts=fltp,atrim=0:{dur},asetpts=PTS-STARTPTS[a{n}]')
        else:
            extra.append(dur); fl.append(f'[{len(segs)+len(extra)-1}:a]aformat=channel_layouts=stereo:sample_fmts=fltp[a{n}]')
    for d in extra: ins+=['-f','lavfi','-t',str(d),'-i','anullsrc=r=48000:cl=stereo']
    total=sum(durs)-XF*(len(segs)-1)
    vl,al='[v0]','[a0]'; acc=durs[0]
    for n in range(1,len(segs)):
        fl.append(f'{vl}[v{n}]xfade=transition=fade:duration={XF}:offset={acc-XF:.3f}[vx{n}]')
        fl.append(f'{al}[a{n}]acrossfade=d={XF}[ax{n}]')
        vl,al=f'[vx{n}]',f'[ax{n}]'; acc+=durs[n]-XF
    fl.append(f'{vl}fade=t=in:st=0:d=1.2,fade=t=out:st={total-1.2:.3f}:d=1.2[vout]')
    fl.append(f'{al}afade=t=in:st=0:d=2,afade=t=out:st={total-1.6:.3f}:d=1.6,loudnorm=I=-16:TP=-1.5,aresample=48000[aout]')
    out=f'../media/{key}-film.mp4'
    cmd=['ffmpeg','-nostdin','-y','-loglevel','error',*ins,'-filter_complex',';'.join(fl),'-map','[vout]','-map','[aout]',
         '-c:v','libx264','-crf','30','-preset','slow','-maxrate','1500k','-bufsize','3000k','-movflags','+faststart','-c:a','aac','-b:a','128k',out]
    r=subprocess.run(cmd,capture_output=True,text=True)
    if r.returncode: print(key,'FAILED',r.stderr[-600:]); continue
    used=[]
    for clip,_,_ in segs:
        k,i=clip.rsplit('-',1); m=V[k][int(i)]
        c={'title':m['title'],'artist':m['artist'],'lic':m['lic'],'page':m['page']}
        if c not in used: used.append(c)
    byk[key]['film']={'src':f'media/{key}-film.mp4','fx':spec.get('fx',''),'credits':used}
    print(key,'ok',f'{total:.0f}s',f'{os.path.getsize(out)/1e6:.1f}MB',flush=True)
json.dump(G,open('festivals.json','w'),ensure_ascii=False,indent=1)
