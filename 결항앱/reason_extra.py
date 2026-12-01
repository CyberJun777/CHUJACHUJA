# 2026-12-01 도양님 요청: 배가 운항하지 않을 때 그 이유를 눈에 띄게 안내한다.
# 자료의 why 값(기상악화, 운영적자, 선박검사 등)을 그대로 보여 주고, 쉬운 말 설명을 붙인다. 원래 계산·자료는 바꾸지 않는다.
HEAD='''<script>window.SYwhy=(function(){
var M={'기상악화':'바람과 파도가 높아 안전을 위해 운항을 멈췄습니다.','운영적자':'승객이 적어 선사가 이 편을 쉽니다. 날씨 때문은 아닙니다.','선박검사':'배 정기 검사 기간이라 쉽니다. 날씨 때문은 아닙니다.','선박정비':'배를 정비하느라 쉽니다. 날씨 때문은 아닙니다.','정비':'배를 정비하느라 쉽니다. 날씨 때문은 아닙니다.'};
function e(s){return String(s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
return {box:function(list){if(!list||!list.length)return '';return '<span class="reason"><b>운항하지 않는 이유</b>'+list.map(function(w){return '<span><strong>'+e(w)+'</strong> '+e(M[w]||'선사가 알린 사유입니다.')+'</span>'}).join('')+'</span>'},
chip:function(w){return w?'<span class="reason-chip">'+e(w)+'</span>':''},
of:function(L,ship){var a=[];(L.schedule||[]).forEach(function(x){if(x.ship===ship&&x.se!=='정상'&&x.why&&a.indexOf(x.why)<0)a.push(x.why)});return a.length?' · 사유: '+a.join(', '):''}}})()</script>
<style>.reason{display:block;margin-top:8px;padding:8px 10px;border-radius:10px;background:#eef4ff;color:#1e3a8a;font-size:14px;line-height:1.45;word-break:keep-all;white-space:normal}
.reason b{display:block;font-size:13px;color:#1d4ed8;margin-bottom:2px}.reason span{display:block}.reason strong{color:#1d4ed8}
.reason-chip{display:inline-block;margin-left:6px;padding:1px 8px;border-radius:999px;background:#eef4ff;color:#1d4ed8;font-style:normal;font-weight:600;font-size:.92em;white-space:nowrap}</style>
'''
def apply(t):
    def rep(a,b):
        nonlocal t
        assert t.count(a)==1,('reason_extra: 찾을 수 없음',a[:60]); t=t.replace(a,b)
    rep("""<span class="why">'+esc(a.txt)+(a.why.length?' · 사유: '+esc(a.why.join(', ')):'')+'</span></div>""",
        """<span class="why">'+esc(a.txt)+'</span>'+(a.n&&a.ok<a.n?SYwhy.box(a.why):'')+'</div>""")
    rep("""+(s.why?' · '+esc(s.why):'')+'</em>""","""+'</em>'+(s.se!=='정상'?SYwhy.chip(s.why):'')+'""")
    rep("""?'오늘은 기상 악화로 운항하지 않음':'오늘은 휴항';""","""?'오늘은 기상 악화로 운항하지 않음':'오늘은 휴항'+SYwhy.of(L,s.name);""")
    return HEAD+t
