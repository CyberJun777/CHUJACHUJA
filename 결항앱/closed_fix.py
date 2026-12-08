# 2026-12-08 이도양 요청: "산타모니카 공홈 들어가서 운항 스케쥴 확인해서 시간 제대로 알려주고 결항됐는데 확률이 왜 나오니"
# 뱃길 화면의 원래 스크립트에 세 가지를 덧붙인다(원래 계산·자료 구조는 그대로).
#  1) 선사가 운영적자로 아예 편성하지 않은 빈 시간(1100·1330 등)은 목록에서 뺀다. 그 배의 다른 편이 있을 때만.
#     씨월드고속훼리 홈페이지 주간 스케줄에는 산타모니카가 하루 한 번 왕복(진도 출항, 제주 출항)만 있다.
#  2) 오늘 이미 결항·휴항인 반나절의 예보 줄에는 확률 대신 "결항"/"휴항"을 쓴다.
#  3) 선사 홈페이지에서 받은 산타모니카 추자 출항 시각(D.sf)이 오늘 것이면 배 상태 칸에 함께 보여 준다.
# 쓰는 법: python3 closed_fix.py 입력.html [출력.html]  (출력이 없으면 덮어씀). 이미 적용된 파일은 그대로 둔다.
import sys

MARK = '/*closed_fix*/'
A = "D.ships=D.ships.filter(function(s){return s.last>='2025'});"
A_ADD = MARK + r"""(function(){var L=D.live;if(!L||!L.schedule)return;var by={};L.schedule.forEach(function(x){(by[x.ship]=by[x.ship]||[]).push(x)});
  L.schedule=L.schedule.filter(function(x){return !(x.se==='비운'&&x.why==='운영적자'&&by[x.ship].some(function(y){return y.why!=='운영적자'}))})})();
  function sfShut(s,f){var L=D.live;if(isStale()||f.ef.slice(0,8)!==L.date)return '';var pm=f.ef.slice(8,10)==='12';
    var r=(L.schedule||[]).filter(function(x){return x.ship===s.name&&((+x.t>=1200)===pm)});
    if(!r.length||r.some(function(x){return x.se==='정상'}))return '';
    return r.some(function(x){return x.se==='통제'||x.why==='기상악화'})?'결항':'휴항'}
  function sfLine(s){var F=D.sf;if(!F||s.name!=='산타모니카'||isStale()||F.date!==D.live.date)return '';
    function t(c){return '제주행 '+esc(c['추자→제주']||'-')+' · 진도행 '+esc(c['추자→진도']||'-')}
    function has(c){return c&&(c['추자→제주']||c['추자→진도'])}
    function off(c){return /결항|휴항/.test((c['추자→제주']||'')+(c['추자→진도']||''))&&!/\d/.test((c['추자→제주']||'')+(c['추자→진도']||''))}
    var c=F.chuja||{},n=F.next||{},nc=n.chuja||{},h='';
    if(has(c))h+=off(c)?'선사 홈페이지에도 오늘 결항으로 올라 있습니다.':'선사 홈페이지 시간표, 오늘 추자 출항: '+t(c);
    if(has(nc)&&off(c))h+=' 내일('+(+String(n.date).slice(4,6))+'/'+(+String(n.date).slice(6))+') 추자 출항: '+t(nc);
    return h?'<span class="why">'+h+'</span>':''}"""
B = "hi=prob(s.pts,f.wh2,f.s2),tone=p<15?'ok':p<40?'warn':'bad';"
B_ADD = "var cx=sfShut(s,f);"
C = "(hi>p+9?"
C_NEW = "(!cx&&hi>p+9?"
E = "'<span class=\"p\" style=\"color:var(--'+tone+')\">'+p+'%</span>'"
E_NEW = "(cx?'<span class=\"p\" style=\"color:var(--bad)\">'+cx+'</span>':" + E + ")"
G = "function shipRow(s){var a=shipState(s);"
G_NEW = "function shipRow(s){return shipRow0(s).replace('</div>',sfLine(s)+'</div>')}\n  function shipRow0(s){var a=shipState(s);"


# 4) 기상악화로 쉬는 편은 "휴항"이 아니라 "결항"으로 쓴다(날씨=결항, 선사 사정=휴항).
MARK2 = '/*closed_fix2*/'
H = "else if(of===n){cls='';st='휴항';"
H_NEW = "else if(of===n){" + MARK2 + "var wx=r.some(function(x){return x.why==='기상악화'});cls=wx?'bad':'';st=wx?'결항':'휴항';"
I = "s.se==='비운'?'':s.st==="
I_NEW = "s.se==='비운'?(s.why==='기상악화'?'bad':''):s.st==="
J = "s.se==='비운'?'휴항':"
J_NEW = "s.se==='비운'?(s.why==='기상악화'?'결항':'휴항'):"


def _rep(h, pairs):
    for old, new in pairs:
        if h.count(old) != 1:
            raise SystemExit('closed_fix: 자리를 찾지 못함 ' + old[:40])
        h = h.replace(old, new)
    return h


# 5) 이유 안내(reason_extra)의 '운항 스케줄 보기' 목록도 같은 말로. 이 덧붙임이 없는 화면이면 건너뛴다.
K = "x.se==='비운'?'휴항':'정상 운항 · '"
K_NEW = "x.se==='비운'?(x.why==='기상악화'?'결항':'휴항'):'정상 운항 · '"
M = "c=x.se==='통제'?'bad':x.se==='비운'?'off':'ok'"
M_NEW = "c=x.se==='통제'||x.why==='기상악화'?'bad':x.se==='비운'?'off':'ok'"

# 6) 2026-12-08 밤 발표 전 점검(도양님: "이장님이 배를 타고 오시니 절대 틀리면 안 된다").
#    공식 기록이 정상 운항이면 확률 숫자 대신 "운항"을 쓰고, 확률은 예측이라고 분명히 적는다.
MARK3 = '/*closed_fix3*/'
REQ3 = (
    ("if(!r.length||r.some(function(x){return x.se==='정상'}))return '';",
     "if(!r.length)return '';" + MARK3 + "if(r.every(function(x){return x.se==='정상'}))return '운항';if(r.some(function(x){return x.se==='정상'}))return '';"),
    ("(cx?'<span class=\"p\" style=\"color:var(--bad)\">'+cx+'</span>':",
     "(cx?'<span class=\"p\" style=\"color:var(--'+(cx==='운항'?'ok':'bad')+')\">'+cx+'</span>':"),
    ("일은 통제됐습니다(결항 확률 '+p+'%).'",
     "일은 통제됐습니다(과거 기록으로 낸 결항 확률 '+p+'%, 예측값).'"),
    ("' 앞으로의 예보와 결항 확률'", "' 앞으로의 결항 확률 (예측)'"),
    ("차이가 날 수 있습니다.';",
     "차이가 날 수 있습니다. 확률은 과거 기록으로 낸 예측이며, 실제 운항과 결항은 선사 발표를 따릅니다.';"),
)
# 홈 화면(안내 앱에만 있음): 오늘 공식 기록이 모두 정상이면 "결항 NN%" 대신 "운항", 오늘 이미 정해진 반나절은 예보 경고에서 뺀다.
OPT3 = (
    ("(p===null||off?'muted':p<15?'ok':p<40?'warn':'bad')",
     "(p===null||off?'muted':(!G.stale()&&left.length&&left.length===L.schedule.filter(function(x){return x.ship===s.name}).length)?'ok':p<15?'ok':p<40?'warn':'bad')"),
    ("(p===null||off?'–':'결항 '+p+'%')",
     "(p===null||off?'–':(!G.stale()&&left.length&&left.length===L.schedule.filter(function(x){return x.ship===s.name}).length)?'운항':'결항 '+p+'%')"),
    ("F.forEach(function(f){var pp=G.prob(",
     "F.forEach(function(f){if(!G.stale()&&f.ef.slice(0,8)===L.date)return;var pp=G.prob("),
    ("'<b>'+when+'에는 배가 뜨지 않을 수 있어요.</b> 예보 파고 '+f.wh1.toFixed(1)+'~'+f.wh2.toFixed(1)+' m, '+worst.s.name+' 결항 확률 '+worst.p+'%'",
     "'<b>'+when+'에는 바다가 거칠어질 전망이에요.</b> 예보 파고 '+f.wh1.toFixed(1)+'~'+f.wh2.toFixed(1)+' m, '+worst.s.name+' 결항 확률 '+worst.p+'%(과거 기록으로 낸 예측, 실제 운항은 선사 발표)'"),
)


def apply3(h):
    if MARK3 not in h:
        h = _rep(h, REQ3)
    for old, new in OPT3:
        if h.count(old) == 1:
            h = h.replace(old, new)
    return h


# 7) 2026-12-08 밤 점검 뒤 도양님 결정("안내봇과 말 불일치만 고치기", "날짜랑 확률만 표기하자 너무 지저분하다").
#    - 안내봇: 기상악화로 못 뜬 편은 "결항", 선사 사정은 "휴항". 예보 답은 날짜와 확률만, 오늘 이미 정해진 반나절은 확률 대신 결항·휴항·운항.
#    - 결항 확률 칸: 날씨가 아닌 선사 사정으로 쉬는 날은 "오늘 결항"이 아니라 "오늘 휴항".
#    - 예보 목록: 날짜와 확률만(파고·풍속·날씨·"예보 상단이면"은 뺌).
MARK4 = '/*closed_fix4*/'
REQ4 = (
    ("window.__G={D:D,prob:prob,", "window.__G={shut:sfShut," + MARK4 + "D:D,prob:prob,"),
    ("$('label').textContent='오늘 결항';",
     "$('label').textContent=rest.some(function(x){return x.se==='통제'||x.why==='기상악화'})?'오늘 결항':'오늘 휴항';"),
    ("'<span class=\"w\"><b>파고 '+f.wh1.toFixed(1)+'~'+f.wh2.toFixed(1)+' m · 풍속 '+f.s1+'~'+f.s2+' m/s</b>'+f.wf+(!cx&&hi>p+9?' · 예보 상단이면 '+hi+'%':'')+'</span>'+",
     "'<span class=\"w\"></span>'+"),
)
# 안내봇(chatbot_extra)이 붙은 화면에만 있다.
OPT4 = (
    ("function stText(x){return x.se==='통제'?'운항 통제':x.se==='비운'?'휴항':",
     "function stText(x){return x.se==='통제'?'결항':x.se==='비운'?(x.why==='기상악화'?'결항':'휴항'):"),
    ("return '<li>'+when(f.ef)+': 파고 '+f.wh1.toFixed(1)+'~'+f.wh2.toFixed(1)+' m, '+e(f.wf)+' → <b>'+p+'%</b>'+(p<15?' (운항 가능성 높음)':p<40?' (주의)':' (결항 가능성 큼)')+'</li>'",
     "var cx=G().shut?G().shut(s,f):'';return '<li>'+when(f.ef)+' <b>'+(cx||p+'%')+'</b></li>'"),
    ("'<p>기상청 해상예보로 계산한 '+e(s.name)+' 결항 확률입니다.</p><ul>'",
     "'<p>'+e(s.name)+' 결항 확률(예측)입니다.</p><ul>'"),
)


def apply4(h):
    if MARK4 not in h:
        h = _rep(h, REQ4)
    for old, new in OPT4:
        if h.count(old) == 1:
            h = h.replace(old, new)
    return h


def apply(h):
    if K in h and h.count(K) == 1 and h.count(M) == 1:
        h = h.replace(K, K_NEW).replace(M, M_NEW)
    if MARK2 not in h:
        h = _rep(h, ((H, H_NEW), (I, I_NEW), (J, J_NEW)))
    if MARK not in h:
        for old, new in ((A, A + '\n  ' + A_ADD), (B, B + B_ADD), (C, C_NEW), (E, E_NEW), (G, G_NEW)):
            if h.count(old) != 1:
                raise SystemExit('closed_fix: 자리를 찾지 못함 ' + old[:40])
            h = h.replace(old, new)
    return apply4(apply3(h))


if __name__ == '__main__':
    src = sys.argv[1]
    dst = sys.argv[2] if len(sys.argv) > 2 else src
    h = open(src, encoding='utf-8').read()
    open(dst, 'w', encoding='utf-8').write(apply(h))
    print('closed_fix 적용:', dst)
