#!/usr/bin/env python3
# 신양愛소리 v2 빌드: src/(화면) + ../결항앱/(자료) → 파일 하나.
#   python3 build.py          → dist/artifact.html(게시용 조각), ../v2/신양애소리_v2.html(혼자 열리는 파일)
#   python3 build.py --apk    → 위에 더해 android/assets/index.html(글꼴 내장, APK용)
import base64, json, os, re, sys, subprocess, hashlib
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
# 장소 설명과 사진
def img(k): return 'data:image/jpeg;base64,'+base64.b64encode(open(os.path.join(V1,'photos',k+'.jpg'),'rb').read()).decode()
P={}
for n,e in places_extra.PLACES.items():
    o={k:v for k,v in e.items() if k!='ph'}
    if n in content.TEXT: o['t']=content.TEXT[n]
    if n in content.SND: o['snd']=content.SND[n]
    if e.get('ph'): o['ph']=[{'s':img(k),'a':a} for k,a in e['ph']]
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
FONT='https://fonts.googleapis.com/css2?family=Gothic+A1:wght@400;500;600;700;800&display=swap'
body=rd(SRC,'body.html')
def page(fontcss):
    return ('<title>신양愛소리 v2</title>\n<meta name="claude:viewport-fit-sides" content="cover">\n'+fontcss+
            '<style>\n'+css+'</style>\n'+body+'\n<script>\n'+js+'</script>\n')
LINK='<link rel="preconnect" href="https://fonts.googleapis.com">\n<link rel="stylesheet" href="%s">\n'%FONT
HEAD='<!doctype html>\n<html lang="ko">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n<meta name="theme-color" content="#ffffff">\n<style>html,body{height:100%}</style>\n</head>\n<body>\n'
os.makedirs(os.path.join(HERE,'dist'),exist_ok=True)
frag=page(LINK)
open(os.path.join(HERE,'dist','artifact.html'),'w',encoding='utf-8').write(frag)
open(os.path.join(HERE,'신양애소리_v2.html'),'w',encoding='utf-8').write(HEAD+frag+'</body>\n</html>\n')
print('artifact.html',len(frag)//1024,'KB · 자료',D['live']['fetched'])

if '--apk' in sys.argv:
    # 글꼴을 APK 안에 담는다: 화면에 실제로 나오는 글자가 든 조각만 받는다.
    A=os.path.join(HERE,'android','assets'); os.makedirs(os.path.join(A,'fonts'),exist_ok=True)
    chars=set(map(ord,frag)); UA='Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Mobile Safari/537.36'
    def inrange(rng):
        for part in rng.split(','):
            part=part.strip()[2:]
            if '-' in part: a,b=part.split('-'); a,b=int(a,16),int(b,16)
            elif '?' in part: a=int(part.replace('?','0'),16); b=int(part.replace('?','F'),16)
            else: a=b=int(part,16)
            if any(a<=c<=b for c in chars): return True
        return False
    fc=subprocess.run(['curl','-fsS','-m','60','-A',UA,FONT],capture_output=True,text=True,check=True).stdout
    out=[];n=0
    for blk in re.findall(r'@font-face\s*\{[^}]+\}',fc):
        m=re.search(r'unicode-range:\s*([^;]+);',blk)
        if m and not inrange(m.group(1)): continue
        u=re.search(r'url\((https://[^)]+)\)',blk).group(1); fn=hashlib.md5(u.encode()).hexdigest()[:12]+'.woff2'; fp=os.path.join(A,'fonts',fn)
        if not os.path.exists(fp): subprocess.run(['curl','-fsS','-m','60','-o',fp,u],check=True)
        out.append(blk.replace(u,'fonts/'+fn)); n+=1
    open(os.path.join(A,'index.html'),'w',encoding='utf-8').write(HEAD+page('<style>\n'+'\n'.join(out)+'\n</style>\n')+'</body>\n</html>\n')
    print('android/assets/index.html · 글꼴',n,'개')
