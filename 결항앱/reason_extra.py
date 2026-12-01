# 2026-12-01 도양님 요청: 배가 운항하지 않을 때 그 이유를 눈에 띄게 안내한다.
# 자료의 why 값(기상악화, 운영적자, 선박검사 등)을 그대로 보여 주고, 쉬운 말 설명을 붙인다. 원래 계산·자료는 바꾸지 않는다.
HEAD='''<script>window.SYwhy=(function(){
var M={'기상악화':'바람과 파도가 높아 안전을 위해 운항을 멈췄습니다.','운영적자':'승객이 적어 선사가 이 편을 쉽니다. 날씨 때문은 아닙니다.','선박검사':'배 정기 검사 기간이라 쉽니다. 날씨 때문은 아닙니다.','선박정비':'배를 정비하느라 쉽니다. 날씨 때문은 아닙니다.','정비':'배를 정비하느라 쉽니다. 날씨 때문은 아닙니다.'};
function e(s){return String(s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
return {box:function(list){if(!list||!list.length)return '';return '<span class="reason"><b>운항하지 않는 이유</b>'+list.map(function(w){return '<span><strong>'+e(w)+'</strong> '+e(M[w]||'선사가 알린 사유입니다.')+'</span>'}).join('')+'</span>'},
chip:function(w){return w?'<span class="reason-chip">'+e(w)+'</span>':''},
sched:function(r){if(!r||!r.length)return '';
  var li=r.slice().sort(function(a,b){return a.t<b.t?-1:1}).map(function(x){
    var st=x.se==='통제'?'운항 통제':x.se==='비운'?'휴항':'정상 운항 · '+(x.st==='출항전'?'출항 전':x.st==='운항중'?'운항 중':x.st==='완료'?'도착':(x.st||'예정')),c=x.se==='통제'?'bad':x.se==='비운'?'off':'ok';
    return '<li><time>'+x.t.slice(0,2)+':'+x.t.slice(2)+'</time><span class="sr">'+e(x.frm)+' → '+e(x.to)+(x.se!=='정상'&&x.why?'<small>'+e(x.why)+'</small>':'')+'</span><span class="ss '+c+'">'+st+'</span></li>'}).join('');
  return '<details class="sched-more"><summary>운항 스케줄 보기 ('+r.length+'편)</summary><ul>'+li+'</ul></details>'},
of:function(L,ship){var a=[];(L.schedule||[]).forEach(function(x){if(x.ship===ship&&x.se!=='정상'&&x.why&&a.indexOf(x.why)<0)a.push(x.why)});return a.length?' · 사유: '+a.join(', '):''}}})()</script>
<style>.reason{display:block;margin-top:8px;padding:8px 10px;border-radius:10px;background:#eef4ff;color:#1e3a8a;font-size:14px;line-height:1.45;word-break:keep-all;white-space:normal}
.reason b{display:block;font-size:13px;color:#1d4ed8;margin-bottom:2px}.reason span{display:block}.reason strong{color:#1d4ed8}
.shipnow li>details.sched-more{grid-column:1/-1}
.sched-more summary{cursor:pointer;list-style:none;display:inline-flex;align-items:center;gap:6px;min-height:44px;padding:0 14px;border-radius:999px;border:1px solid #bfd3ff;color:#1d4ed8;font-weight:600;font-size:14px;background:#fff}
.sched-more summary::-webkit-details-marker{display:none}.sched-more summary::after{content:'▾';font-size:12px}.sched-more[open] summary::after{content:'▴'}
.sched-more ul{list-style:none;margin:8px 0 0;padding:0;border:1px solid #e3ebfb;border-radius:12px;overflow:hidden}
.shipnow .sched-more li{display:grid!important;grid-template-columns:52px 1fr auto!important;gap:8px;align-items:center;padding:9px 12px!important;border-top:1px solid #eef2fa!important;font-size:14px}
.sched-more li:first-child{border-top:0!important}.sched-more time{font-weight:700;font-variant-numeric:tabular-nums}
.shipnow .sched-more .sr{display:block;margin:0;color:inherit;font-size:14px}.shipnow .sched-more .sr small{display:block;color:#1d4ed8;font-size:12.5px}.shipnow .sched-more .ss{display:inline-block;margin:0;justify-self:end;font-size:13px;font-weight:600;padding:2px 9px;border-radius:999px;background:#eef4ff;color:#1d4ed8;white-space:nowrap}
.shipnow .sched-more .ss.off{background:#f1f3f6;color:#5b6472}.shipnow .sched-more .ss.bad{background:#fdecec;color:#b42318}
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
    rep("""'+a.st+'</span></li>'}""","""'+a.st+'</span>'+SYwhy.sched(a.r)+'</li>'}""")
    return HEAD+t
