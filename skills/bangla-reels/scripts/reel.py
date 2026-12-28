"""Bangla Reels. Python 3.10+, FFmpeg with libass and zscale."""
from pathlib import Path
import os, sys, json, shutil, subprocess, re, tempfile, math
home=Path(__file__).resolve().parents[1]
def binary(name):
    exe=name+('.exe' if os.name=='nt' else '')
    path=shutil.which(exe) or Path(os.getenv('APPDATA',''))/'wtf.tonho.omniget/bin'/exe
    if not Path(path).is_file(): raise SystemExit(f'Install {exe} or add it to PATH')
    return str(path)
def ff(*args,cwd=None):
    subprocess.run([binary('ffmpeg'),'-nostdin','-hide_banner','-loglevel','error','-n',*map(str,args)],cwd=cwd,check=True)
def probe(f):
    return json.loads(subprocess.check_output([binary('ffprobe'),'-v','error','-show_streams','-show_format','-of','json',str(f)]))
def read(f): return json.loads(f.read_text(encoding='utf-8-sig'))
def stamp(t,ass=True):
    n=round(t*(100 if ass else 1000))
    sec,r=divmod(n,100 if ass else 1000)
    return (f'{sec//3600:02}:{sec//60%60:02}:{sec%60:02}')+(f'.{r:02}' if ass else f',{r:03}')
def check(ok,msg):
    if not ok: raise SystemExit(msg)
def clean(s):
    check(isinstance(s,str) and not any(x in s for x in '{}\\\r\n'),'Remove line breaks and ASS control characters')
    return s
def script(p,t,D):
    def col(k):
        s=t[k]
        check(re.fullmatch('#[0-9a-fA-F]{6}',s),k)
        return '&H'+s[5:]+s[3:5]+s[1:3]+'&'
    ac,fg,bg=map(col,['accent','text','panel'])
    font=clean(t['font'])
    check(',' not in font and 0<=t['opacity']<=1,'Check font and opacity')
    out=[f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: A,{font},90,&H00FFFFFF,&H00FFFFFF,&H00140C08,&H80000000,-1,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"""]
    def event(a,b,l,fx,txt):
        out.append(f'Dialogue: {l},{stamp(a)},{stamp(b)},A,,0,0,0,,{{{fx}}}{txt}')
    def pos(x,y,slide=False):
        return rf"\move({x-42},{y},{x},{y},0,{t['slideMs']})" if slide else rf'\pos({x},{y})'
    def panel(a,b,x,y,w,h,slide=False):
        path=f'm 20 0 l {w-20} 0 b {w} 0 {w} 0 {w} 20 l {w} {h-20} b {w} {h} {w} {h} {w-20} {h} l 20 {h} b 0 {h} 0 {h} 0 {h-20} l 0 20 b 0 0 0 0 20 0'
        event(a,b,0,pos(x,y,slide)+rf"\an7\1c{bg}\1a&H{round(255*(1-t['opacity'])):02X}&\p1",path)
    srt=[]
    for rows in [p['captions'],p['cards']]:
        prev=0
        for a,b,*rest in rows:
            check(prev<=a<b<=D+.02,f'Bad time or overlap at {a}, length {D}')
            prev=b
    for i,(a,b,*line) in enumerate(p['captions'],1):
        words=list(map(clean,line[::2]))
        times=[a]+line[1::2]+[b]
        check(len(times)==len(words)+1 and all(x<y for x,y in zip(times,times[1:])),f'Caption {i}')
        txt=' '.join(words)
        srt.append(f'{i}\n{stamp(a,False)} --> {stamp(b,False)}\n{txt}\n')
        x,y=t['captionX'],t['captionY']
        units=sum(.22 if c in 'ােিৈীোুূ্ৃ ' else .57 for c in txt)
        size=min(t['captionSize'],int(813/max(1,units)))
        w=min(900,max(340,round(units*size+108)))
        panel(a,b,x-w//2,y-76,w,148)
        for j,word in enumerate(words):
            msg=' '.join(r'{\1c'+(ac if t['highlight'] and j==k else fg)+'}'+v for k,v in enumerate(words))
            event(times[j],times[j+1],2,pos(x,y)+rf'\fs{size}\bord3\shad2',msg)
    if t['cards']:
        x,y,w=t['cardX'],t['cardY'],t['cardWidth']
        for i,(a,b,tag,title) in enumerate(p['cards'],1):
            panel(a,b,x,y,w,155,True)
            event(a,b,1,pos(x+76,y+77,True)+rf'\fs56\1c{ac}',f'{i:02}')
            for dy,key,txt,c in [(45,'cardTagSize',tag,ac),(101,'cardTitleSize',title,fg)]:
                event(a,b,1,pos(x+145,y+dy,True)+rf"\an4\fs{t[key]}\1c{c}",clean(txt))
            event(a,b,1,pos(x+30,y+145)+rf'\an7\1c{ac}\fscx0\t(0,{round((b-a)*1000)},\fscx100)\p1',f'm 0 0 l {w-60} 0 {w-60} 4 0 4')
    return '\n'.join(out)+'\n','\n'.join(srt)

def audio(p,t,src,dest,shots,D):
    args=['-i',src]
    g=[]
    mix=['[voice]']
    for i,(a,v,n,d,z) in enumerate(shots):
        g.append(f'[0:a:0]atrim=start={a}:duration={d},asetpts=PTS-STARTPTS,apad=whole_dur={d},atrim=duration={d},afade=t=in:d=0.009,afade=t=out:st={d-.018}:d=0.017[a{i}]')
    g.append(''.join(f'[a{i}]' for i in range(len(shots)))+f'concat=n={len(shots)}:v=0:a=1,highpass=f=80,afftdn=nr=8:nf=-40,equalizer=f=3000:t=q:w=1:g=1.5,loudnorm=I=-15:LRA=7:TP=-2,aresample=48000,aformat=channel_layouts=stereo[voice]')
    ix=0
    for k in ['music','pop','whoosh']:
        if not p.get(k) or (k!='music' and not (p['cards'] and t['cards'])): continue
        ix+=1
        if k=='music': args+=['-stream_loop','-1']
        args+=['-i',root/p[k]]
        if k=='music':
            g.append(f"[{ix}:a]atrim=duration={D},volume={t['musicDb']}dB,afade=t=out:st={max(0,D-.5)}:d=0.5[bed]")
            mix.append('[bed]')
        else:
            for j,row in enumerate(p['cards']):
                if k=='whoosh' and j%2==0: continue
                ms=max(0,round(row[0]*1000)-(170 if k=='whoosh' else 0))
                name=f'[{k}{j}]'
                g.append(f"[{ix}:a]atrim=duration=0.6,afade=t=out:st=0.42:d=0.17,volume={t['sfxDb']-(4 if k=='whoosh' else 0)}dB,adelay={ms}:all=1"+name)
                mix.append(name)
    g.append(''.join(mix)+f'amix=inputs={len(mix)}:duration=first:normalize=0,alimiter=limit=0.91:level=0:latency=1[a]')
    ff(*args,'-filter_complex',';'.join(g),'-map','[a]',dest)

if __name__=='__main__':
    if len(sys.argv)!=3: raise SystemExit('python3 reel.py project.json NEW_OUTPUT_DIRECTORY')
    project=Path(sys.argv[1]).resolve()
    root=project.parent
    p=read(project)
    src=root/p['source']
    meta=probe(src)
    video=next(x for x in meta['streams'] if x['codec_type']=='video')
    check(any(x['codec_type']=='audio' for x in meta['streams']),'Select a narrated clip')
    hdr=video.get('color_transfer') in ['arib-std-b67','smpte2084'] if p['hdr']=='auto' else p['hdr']
    theme=p['theme']
    t=read(root/theme if theme.endswith('.json') else home/'themes'/(theme+'.json'))
    fps=p['fps']
    check(fps in [30,60] and p['clips'],'Choose 30 or 60 fps and provide cuts')
    shots=[]
    for c in p['clips']:
        a=c['in']; v=c.get('visual',a); z=c.get('zoom',1)
        n=round((c['out']-a)*fps)
        check(min(a,v)>=0 and n>=3 and 1<=z<=1.5 and max(a,v)+n/fps<=float(meta['format']['duration'])+.03,'Invalid clip '+str(c))
        shots.append((a,v,n,n/fps,z))
    D=sum(x[2] for x in shots)/fps
    ass,srt=script(p,t,D)
    out=Path(sys.argv[2]).resolve()
    out.mkdir(parents=True,exist_ok=False)
    (out/'titles.ass').write_text(ass,encoding='utf-8-sig')
    (out/'captions.srt').write_text(srt,encoding='utf-8')
    (out/'theme.json').write_text(json.dumps(t,indent=2,ensure_ascii=False),encoding='utf8')
    shutil.copyfile(project,out/'timeline.json')
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        tmp=Path(tmp)
        shutil.copytree(home/'assets/fonts',tmp/'fonts')
        shutil.copyfile(out/'titles.ass',tmp/'titles.ass')
        audio(p,t,src,tmp/'audio.wav',shots,D)
        grade=''
        if hdr:
            grade=f"zscale=t=linear:npl={t['hdrNpl']},format=gbrpf32le,zscale=p=bt709,tonemap=mobius:param=0.14:desat=0.85:peak={t['hdrPeak']},zscale=t=bt709:m=bt709:r=tv,format=yuv420p,eq=gamma=1.03,"
        off=0
        for i,(a,v,n,d,z) in enumerate(shots):
            w=round(540*z)*2; h=round(960*z)*2
            vf=f"fps={fps},scale={w}:{h}:force_original_aspect_ratio=increase:force_divisible_by=2,crop=1080:1920:(iw-ow)/2:(ih-oh)*0.39,setsar=1,{grade}eq=saturation={t['saturation']},setpts=PTS-STARTPTS+{off},ass=titles.ass:fontsdir=fonts:shaping=complex,setpts=PTS-STARTPTS"
            ff('-ss',v,'-i',src,'-vf',vf,'-an','-frames:v',n,'-c:v','libx264','-preset','veryfast','-crf',t['crf'],'-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-map_metadata',-1,f'{i}.mp4',cwd=tmp)
            off+=n
            print('Shot',i+1,'of',len(shots),flush=True)
        (tmp/'list.txt').write_text(''.join(f'file {i}.mp4\n' for i in range(len(shots))))
        final=out/'reel.mp4'
        ff('-f','concat','-safe',0,'-i','list.txt','-i','audio.wav','-map','0:v','-map','1:a','-map_metadata',-1,'-c:v','copy','-c:a','aac','-b:a','224k','-movflags','+faststart',final,cwd=tmp)
    m=probe(final)
    check(all(abs(float(x['duration'])-D)<.07 for x in m['streams']) and int(m['streams'][0]['nb_frames'])==off,'Check duration and source boundaries')
    ff('-i',final,'-vf',f'fps={8/D},scale=225:400,tile=4x2','-frames:v',1,out/'review.jpg')
    print(final)

