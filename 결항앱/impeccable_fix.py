# 2026-11-30 디자인 진단(impeccable critique·harden) 반영분 가운데 모양에 관한 것.
# Manus 덮어쓰기 CSS(manus_polish.css)는 그대로 두고, 맨 뒤에 덧붙여 필요한 값만 바꾼다.
# 동작(운항 판정 문구, 메인 운항 카드, 관광지 목록 이동)은 tpl.html·mkguide.py에 있다.
CSS='''
/* Legibility outdoors and for older visitors: larger tab labels, 44px touch targets. */
.bottom-nav button{font-size:clamp(11px,3.1vw,12.5px);letter-spacing:-.03em;min-height:64px}
.bottom-nav button b{font-weight:600;word-break:keep-all}
.nv-me,.nv-go a,.nv-ask button,.zoom button,.tolist{min-height:44px}
.nv-go a{padding:10px 18px}.nv-ask button{padding:9px 18px}
.view:not(#view-home)>.back:first-child{min-height:44px;display:inline-flex;align-items:center}
/* Home: today's ferry answer, the first thing an anxious traveller looks for. */
.home-now{margin:6px 16px 0;padding:18px 18px 16px;border:1px solid var(--line);border-radius:18px;background:var(--surface);display:flex;flex-direction:column;gap:10px}
.home-now h2{margin:0;font-size:18px;line-height:1.35;letter-spacing:-.02em}
.home-now .shipnow li{padding:12px 0}
.home-now .hint{margin:0}
.home-now .cta{margin-top:2px;min-height:48px}
.home-empty{margin:0;font-size:15px;line-height:1.6}
/* Places tab: way back to the list from a place card. */
.tolist{align-self:flex-start;margin-top:10px;padding:0 4px 0 0;border:0;background:transparent;color:var(--sea);font:inherit;font-size:15px;font-weight:700;cursor:pointer}
/* Source note now sits beside the method section: a full hairline border, no side bar. */
.notice{border:1px solid var(--line);border-left-width:1px;background:var(--surface);box-shadow:none}
/* Resilience: long names and reasons wrap instead of pushing the status pill off screen. */
.shipnow li{grid-template-columns:minmax(0,1fr) auto}
.shipnow b,.shipnow span,.pick b,.plist span,.sched div{overflow-wrap:anywhere}
.shipnow .pill{white-space:nowrap}
.verdict .basis,.verdict .advice{overflow-wrap:anywhere}
/* Korean copy breaks between words, not inside them. */
.verdict .basis,.advice,.hint,.shipnow .why,.home-intro p,.home-empty,.notice,.nv-go small{word-break:keep-all}
::selection{background:var(--sea-soft);color:var(--ink)}
'''
def apply(t):
    blk='<style id="ix-css">'+CSS+'</style>\n'
    i=t.rindex('</body>') if '</body>' in t else len(t)
    return t[:i]+blk+t[i:]
