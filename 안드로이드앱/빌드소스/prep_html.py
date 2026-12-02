# 이미 완성된 파일 하나짜리 화면(예: v1.8/신양애소리_v1.8.html)을 APK에 담을 app/assets/index.html로 바꾼다.
# 구글 글꼴 링크를 지우고, 화면에 쓰인 글자가 든 글꼴 파일만 받아 APK 안에 넣는다. 사용: python3 prep_html.py 화면.html
import re,subprocess,os,sys,hashlib
HERE=os.path.dirname(os.path.abspath(__file__)); src=open(sys.argv[1],encoding='utf-8').read(); os.chdir(HERE)
os.makedirs('app/assets/fonts',exist_ok=True)
chars=set(map(ord,src))
UA='Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Mobile Safari/537.36'
links=re.findall(r'<link rel="stylesheet" href="(https://fonts\.googleapis\.com/css2[^"]+)">',src)
def inrange(rng):
    for part in rng.split(','):
        part=part.strip()[2:]
        if '-' in part: a,b=part.split('-'); a,b=int(a,16),int(b,16)
        elif '?' in part: a=int(part.replace('?','0'),16); b=int(part.replace('?','F'),16)
        else: a=b=int(part,16)
        if any(a<=c<=b for c in chars): return True
    return False
allcss=[];tot=0
for l in links:
    css=subprocess.run(['curl','-fsS','-m','60','-A',UA,l.replace('&amp;','&')],capture_output=True,text=True,check=True).stdout
    for blk in re.findall(r'@font-face\s*\{[^}]+\}',css):
        m=re.search(r'unicode-range:\s*([^;]+);',blk)
        if m and not inrange(m.group(1)): continue
        u=re.search(r'url\((https://[^)]+)\)',blk).group(1)
        fn=hashlib.md5(u.encode()).hexdigest()[:12]+'.woff2'; p='app/assets/fonts/'+fn
        if not os.path.exists(p): subprocess.run(['curl','-fsS','-m','60','-o',p,u],check=True)
        tot+=os.path.getsize(p); allcss.append(blk.replace(u,'fonts/'+fn))
print(len(allcss),'font files',tot//1024,'KB')
body=src
for l in links: body=body.replace('<link rel="stylesheet" href="%s">'%l,'')
body=re.sub(r'<link rel="preconnect" href="https://fonts\.g[a-z]+\.com"[^>]*>','',body)
assert 'fonts.googleapis' not in body, 'font link left'
assert '</head>' in body
body=body.replace('</head>','<style>\n'+'\n'.join(allcss)+'\n</style>\n</head>',1)
open('app/assets/index.html','w',encoding='utf-8').write(body)
