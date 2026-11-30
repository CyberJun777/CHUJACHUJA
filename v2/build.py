#!/usr/bin/env python3
# 신양愛소리 v2 빌드: src/(화면) + ../결항앱/(자료) → 파일 하나.
#   python3 build.py          → dist/artifact.html(게시용 조각), ../v2/신양애소리_v2.html(혼자 열리는 파일)
#   python3 build.py --apk    → 위에 더해 android/assets/index.html(글꼴 내장, APK용)
import base64, io, json, os, re, sys
HERE=os.path.dirname(os.path.abspath(__file__)); SRC=os.path.join(HERE,'src'); V1=os.path.join(HERE,'..','결항앱')
sys.path.insert(0,V1); sys.path.insert(0,HERE)
import places_extra, nav_extra, content
def rd(*p): return open(os.path.join(*p),encoding='utf-8').read()

# 운항·바다: 두 척만, 화면이 쓰는 값만
d=json.load(open(os.path.join(V1,'data.json'),encoding='utf-8'))
KEEP=('key','name','route','kind','first','last','sail','ctrl','off','dayrate','pts')
# 저장소의 data/live.json(매시간 갱신)이 더 새것이면 그것을 쓴다
LJ=os.path.join(HERE,'..','data','live.json')
if os.path.exists(LJ):
    _l=json.load(open(LJ,encoding='utf-8'))
    if _l.get('fetched','')>d['live'].get('fetched',''): d['live']=_l
D={'ships':[{k:s[k] for k in KEEP} for s in d['ships'] if s['last']>='2025'],'live':d['live']}
assert [s['name'] for s in D['ships']]==['산타모니카','송림블루오션']
# 지도
M=json.load(open(os.path.join(V1,'map.json'),encoding='utf-8'))
assert len(M['pois'])==21
for p in M['pois']:
    if p['n'] in content.SHORT: p['d']=content.SHORT[p['n']]
# 추정 위치가 바다 위에 찍혔으면 가장 가까운 해안선으로 옮긴다(여전히 추정, 점선).
def _polys(d): return [list(zip(n[0::2],n[1::2])) for n in ([float(v) for v in re.findall(r'-?\d+\.?\d*',t)] for t in d.split('M') if t.strip())]
def _inside(P,x,y):
    c=False
    for i in range(len(P)):
        (x1,y1),(x2,y2)=P[i],P[i-1]
        if (y1>y)!=(y2>y) and x<(x2-x1)*(y-y1)/(y2-y1)+x1: c=not c
    return c
_L=_polys(M['land'])
for p in M['pois']:
    if not p.get('approx') or any(_inside(P,p['x'],p['y']) for P in _L): continue
    best=(1e9,None)
    for P in _L:
        for i in range(len(P)):
            (x1,y1),(x2,y2)=P[i-1],P[i]; dx,dy=x2-x1,y2-y1; t=max(0,min(1,((p['x']-x1)*dx+(p['y']-y1)*dy)/((dx*dx+dy*dy) or 1)))
            q=(x1+t*dx,y1+t*dy); d=((q[0]-p['x'])**2+(q[1]-p['y'])**2)**.5
            if d<best[0]: best=(d,q)
    print('해안선으로 옮김:',p['n'],round(best[0],1)); p['x'],p['y']=round(best[1][0],1),round(best[1][1],1)
# 장소 설명과 사진
def img(k):  # 80KB가 넘는 사진은 가로 800px, 품질 72로 다시 눌러 담는다(원본 파일은 그대로)
    raw=open(os.path.join(V1,'photos',k+'.jpg'),'rb').read()
    if len(raw)>80_000:
        from PIL import Image; import io
        im=Image.open(io.BytesIO(raw)).convert('RGB')
        if im.width>800: im=im.resize((800,round(im.height*800/im.width)),Image.LANCZOS)
        o=io.BytesIO(); im.save(o,'JPEG',quality=72,optimize=True,progressive=True)
        if o.tell()<len(raw): raw=o.getvalue()
    return 'data:image/jpeg;base64,'+base64.b64encode(raw).decode()
def thumb(k):  # 목록에 쓰는 작은 사진(168px 정사각형)
    from PIL import Image
    im=Image.open(os.path.join(V1,'photos',k+'.jpg')).convert('RGB'); w,h=im.size; m=min(w,h)
    im=im.crop(((w-m)//2,(h-m)//2,(w-m)//2+m,(h-m)//2+m)).resize((168,168),Image.LANCZOS); b=io.BytesIO(); im.save(b,'JPEG',quality=78,optimize=True)
    return 'data:image/jpeg;base64,'+base64.b64encode(b.getvalue()).decode()
P={}
for n,e in places_extra.PLACES.items():
    o={k:v for k,v in e.items() if k!='ph'}
    if n in content.TEXT: o['t']=content.TEXT[n]
    if n in content.SND: o['snd']=content.SND[n]
    if e.get('ph'): o['ph']=[{'s':img(k),'a':a} for k,a in e['ph']]; o['th']=thumb(e['ph'][0][0])
    P[n]=o
assert set(P)>=set(p['n'] for p in M['pois'])
G=nav_extra.graph()
GEO=dict(LAT0=nav_extra.LAT0,LAT1=nav_extra.LAT1,LON0=nav_extra.LON0,LON1=nav_extra.LON1,C=nav_extra.C,K=nav_extra.KX,MU=round(111320/nav_extra.KX,4))
J=lambda o: json.dumps(o,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
js=rd(SRC,'app.js')
for k,v in (('D',D),('M',M),('P',P),('G',G),('GEO',GEO)):
    a='/*%s*/null'%k; assert js.count(a)==1,k; js=js.replace(a,J(v))
hanja=re.search(r'@font-face\{font-family:\'Sinyang Hanja\'.*?\}',rd(V1,'hanja_font.css'),re.S).group(0)
css=hanja+'\n'+rd(SRC,'tokens.css')+rd(SRC,'app.css')
# 글꼴: 나눔스퀘어라운드 두 굵기(fonts/)를 파일 안에 담는다. 인터넷이 없어도 같은 글꼴로 보인다.
FONTS=(('R',400),('B',700))
def faces(src): return ''.join("@font-face{font-family:'NanumSquareRound';font-style:normal;font-weight:%d;font-display:swap;src:url(%s) format('woff2')}\n"%(w,src(k)) for k,w in FONTS)
def b64(k): return 'data:font/woff2;base64,'+base64.b64encode(open(os.path.join(HERE,'fonts','NanumSquareRound%s.woff2'%k),'rb').read()).decode()
body=rd(SRC,'body.html')
TITLE='<title>신양愛소리 · 추자도 신양2리</title>\n'
META='<meta name="claude:viewport-fit-sides" content="cover">\n'
def style(fontcss): return '<style>\n'+fontcss+css+'</style>\n'
BODY=body+'\n<script>\n'+js+'</script>\n'
def full(fontcss):  # 혼자 열리는 파일: 제목·글꼴·모양은 head에
    return ('<!doctype html>\n<html lang="ko">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n<meta name="theme-color" content="#ffffff">\n'
            +TITLE+'<style>html,body{height:100%}</style>\n'+style(fontcss)+'</head>\n<body>\n'+BODY+'</body>\n</html>\n')
os.makedirs(os.path.join(HERE,'dist'),exist_ok=True)
frag=TITLE+META+style(faces(b64))+BODY   # 게시용 조각(게시할 때 바깥 틀이 씌워진다)
open(os.path.join(HERE,'dist','artifact.html'),'w',encoding='utf-8').write(frag)
open(os.path.join(HERE,'신양애소리_v2.html'),'w',encoding='utf-8').write(full(faces(b64)))
print('artifact.html',len(frag)//1024,'KB · 자료',D['live']['fetched'])

if '--apk' in sys.argv:
    # APK에는 글꼴을 파일로 따로 넣는다(assets/fonts/).
    import shutil
    A=os.path.join(HERE,'android','assets'); os.makedirs(os.path.join(A,'fonts'),exist_ok=True)
    for k,_ in FONTS: shutil.copy(os.path.join(HERE,'fonts','NanumSquareRound%s.woff2'%k),os.path.join(A,'fonts'))
    open(os.path.join(A,'index.html'),'w',encoding='utf-8').write(full(faces(lambda k:'fonts/NanumSquareRound%s.woff2'%k)))
    print('android/assets/index.html · 글꼴',len(FONTS),'개')
