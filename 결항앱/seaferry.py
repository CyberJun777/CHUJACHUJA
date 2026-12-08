# 씨월드고속훼리 홈페이지(seaferry.co.kr) 첫 화면의 '선박 주간 운항 스케줄'에서 산타모니카 시각을 읽는다.
# 결과: {'date':'YYYYMMDD','fetched':'YYYY-MM-DD HH:MM','src':'https://seaferry.co.kr/','chuja':{'추자→제주':'09:10','추자→진도':'17:35'},'dep':{'진도→제주':'08:00','제주→진도':'16:20'}}
# 표시용 참고 자료라 실패하면 None을 돌려주고 갱신은 그대로 진행한다.
import re,html,urllib.request,datetime
TIME=re.compile(r'^(\d\d:\d\d|결항|휴항|정기휴항)')
def parse(s):
    s=re.sub(r'(?is)<(script|style).*?</\1>','',s)
    L=[l.strip() for l in html.unescape(re.sub(r'<[^>]+>','\n',s)).split('\n') if l.strip()]
    i=L.index('선박 주간 운항 스케줄');j=i+1
    while j<len(L) and not re.match(r'^\d\d일\(.\)$',L[j]): j+=1
    days=[]
    while j<len(L) and re.match(r'^\d\d일\(.\)$',L[j]): days.append(L[j][:2]); j+=1
    P={'목포','제주','진도','추자'};out={};d=-1;pair=None;k=j
    while k<len(L)-1:
        a,b=L[k],L[k+1]
        if a in P and b in P:
            pair=(a,b)
            if pair==('목포','제주'):
                d+=1
                if d>=len(days): break
            k+=2;continue
        if a.startswith('산타모니카') and pair and d>=0 and TIME.match(b) and '추자착' not in a:
            out.setdefault(days[d],{})[pair[0]+'→'+pair[1]]=b;k+=2;continue
        k+=1
    return out
def today(now):
    try:
        s=urllib.request.urlopen(urllib.request.Request('https://seaferry.co.kr/',headers={'User-Agent':'Mozilla/5.0'}),timeout=30).read().decode('utf-8','ignore')
        w=parse(s);t=w.get(now.strftime('%d'))
        if not t: return None
        nx=now+datetime.timedelta(days=1);t2=w.get(nx.strftime('%d')) or {}
        return {'date':now.strftime('%Y%m%d'),'fetched':now.strftime('%Y-%m-%d %H:%M'),'src':'https://seaferry.co.kr/',
                'chuja':{k:v for k,v in t.items() if k.startswith('추자')},'dep':{k:v for k,v in t.items() if not k.startswith('추자')},
                'next':{'date':nx.strftime('%Y%m%d'),'chuja':{k:v for k,v in t2.items() if k.startswith('추자')}}}
    except Exception as e:
        print('seaferry 실패',e); return None
