# 2026-12-08 밤, 발표 전날 두 점검에서 찾은 것을 고친다(도양님: "다 고치고 나한테 가져와").
# closed_fix.py를 먼저 적용한 화면 파일에 덧붙인다. 이미 적용된 파일은 자료만 새로 바꾼다.
#  1) 선사(씨월드고속훼리) 홈페이지 주간 시간표의 산타모니카 추자 출항 시각을 담아, 오늘 것이 있으면 배 상태 칸에 보여 준다.
#  2) "제주·완도 해상 특보 없음"에 진도 쪽은 보지 않는다고 밝히고, 결항한 날에도 "좋음"으로 나오던 터미널 "운항 지수"는 뺀다.
#  3) 배 운항 화면과 안내봇에 선사 전화번호를 넣는다(2026-11-30 각 선사 홈페이지에서 확인한 번호).
#  4) 인터넷이 없을 때 뜨는 앱 안 자료를 가장 최근 live.json으로 바꾼다.
#  5) 흐린 초록 글씨를 진하게, 탭 글자 14px, 물어보기 단추 44px, 지도 표시점 누르는 자리 넓힘.
# 쓰는 법: python3 final_fix.py 화면.html live.json [선사시간표.json]
#   선사시간표.json: {"fetched":"YYYY-MM-DD HH:MM","days":{"YYYYMMDD":{"추자→제주":"09:10","추자→진도":"16:25",...}}}
import sys, json, re

MARK = '/*final_fix*/'
CSS = """<style id="fx-css">
:root{--hero:#2f7d44;--sea:#2f7d44}
#uxAsk{min-height:44px}
#uxTab button b,#uxTab a b,nav button b{font-size:14px!important}
.fx-tel{margin:12px 0 0;padding:12px 14px;border:1px solid var(--line);border-radius:12px;font-size:15px;line-height:1.7}
.fx-tel b{display:block;font-size:15px}
.fx-tel a{color:#256b38;font-weight:700;text-decoration:underline}
</style>"""
TEL = ("<div class=\"fx-tel\" id=\"fxTel\"><b>선사에 물어보기</b>"
       "산타모니카 · 씨월드고속훼리 <a href=\"tel:15773567\">1577-3567</a><br>"
       "송림블루오션 · 송림해운 <a href=\"tel:0647588889\">064-758-8889</a></div>")
JS = """<script id="fx-js">(function(){function put(){if(document.getElementById('fxTel'))return;var n=document.getElementById('%s');if(!n)return;n.insertAdjacentHTML('afterend',%s)}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',put);else put()})();</script>"""


def rep(h, old, new, must=True):
    if h.count(old) != 1:
        if must:
            raise SystemExit('final_fix: 자리를 찾지 못함 ' + old[:50])
        return h
    return h.replace(old, new)


def apply(h, live, sfw):
    dump = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    data = "try{var __B2=" + dump(live) + ";if(__B2.fetched>D.live.fetched)D.live=__B2}catch(e){}\n  D.sfw=" + dump(sfw or {}) + ";/*fx-data-end*/"
    if MARK in h:  # 자료만 새로
        return re.sub(r"try\{var __B2=.*?/\*fx-data-end\*/", lambda m: data, h, count=1, flags=re.S)
    h = rep(h, "}catch(e){}\n  try{var __dm=", "}catch(e){}\n  " + MARK + data + "\n  try{var __dm=")
    # 1) 선사 시간표
    h = rep(h, "function sfLine(s){var F=D.sf;",
            "function sfw(){var W=D.sfw&&D.sfw.days,k=kday();if(!W||!W[k])return null;var d=new Date(Date.now()+33*3600e3).toISOString().slice(0,10).replace(/-/g,'');return {date:k,chuja:W[k],next:{date:d,chuja:W[d]||{}}}}\n  function sfLine(s){var F=(D.sf&&D.sf.date===kday())?D.sf:(sfw()||D.sf);")
    h = rep(h, "' · 진도행 '+esc(c['추자→진도']||'-')}", "' · 진도행 '+esc(c['추자→진도']||'-')+(c['제주→진도']&&/\\d/.test(c['제주→진도'])?' (제주 출발 '+esc(c['제주→진도'])+')':'')}")
    # 2) 특보·운항 지수
    h = rep(h, "'제주·완도 해상 특보 없음';", "'제주·완도 해상 특보 없음 (진도 쪽은 이 앱에서 확인하지 않습니다)';")
    h = rep(h, "' m/s · 운항 지수 '+(s.oper||'-')+'</span>", "' m/s</span>")
    h = rep(h, "'제주·완도 해상 특보는 없습니다.'", "'제주·완도 해상 특보는 없습니다(진도 쪽은 이 앱에서 확인하지 않습니다).'", must=False)
    # 3) 선사 전화
    m = re.search(r"\$\('(\w+)'\)\.textContent=!L\.schedule\.length\?'운항 스케줄을 받지 못했습니다", h)
    if not m:
        raise SystemExit('final_fix: 안내 문구 자리를 찾지 못함')
    h = rep(h, "출발 전에 선사 공지를 꼭 확인하세요.</li></ul>';",
            "출발 전에 선사 공지를 꼭 확인하세요. 산타모니카(씨월드고속훼리) 1577-3567, 송림블루오션(송림해운) 064-758-8889.</li></ul>';", must=False)
    # 5) 색·크기
    h = re.sub(r"(?<![-\w])color:#47ae61", "color:#256b38", h, flags=re.I)
    h = rep(h, "'\"><circle cx=\"'+p.x+'\" cy=\"'+p.y+'\" r=\"'+r+'\" fill=\"var(--c'",
            "'\"><circle cx=\"'+p.x+'\" cy=\"'+p.y+'\" r=\"'+(labels?34*k:r)+'\" fill=\"transparent\"/><circle cx=\"'+p.x+'\" cy=\"'+p.y+'\" r=\"'+r+'\" fill=\"var(--c'", must=False)
    tail = CSS + (JS % (m.group(1), json.dumps(TEL, ensure_ascii=False)))
    i = h.rfind('</body>')
    return h[:i] + tail + h[i:] if i >= 0 else h + tail


if __name__ == '__main__':
    p = sys.argv[1]
    live = json.load(open(sys.argv[2], encoding='utf-8'))
    sfw = json.load(open(sys.argv[3], encoding='utf-8')) if len(sys.argv) > 3 else None
    h = open(p, encoding='utf-8').read()
    open(p, 'w', encoding='utf-8').write(apply(h, live, sfw))
    print('final_fix 적용:', p)
