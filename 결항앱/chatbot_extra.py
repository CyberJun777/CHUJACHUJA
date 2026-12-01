# 2026-12-01 v1.2: 정해진 질문형 안내 챗봇(도양님 요청). 외부 AI·API 키·서버 없이 앱 안의 자료로만 답한다.
# 답의 근거: 실시간 운항 편성(D.live.schedule), 추자도 부이·해상예보(D.live.buoy, D.live.fc), 기존 결항 확률 계산(window.__G.prob),
# 관광지 자료(map.json pois, places_extra.PLACES). 자료에 없는 내용(연락처, 요금 등)은 지어내지 않는다.
import json, math, os
HERE=os.path.dirname(os.path.abspath(__file__))

def _places():
    import places_extra as P
    m=json.load(open(os.path.join(HERE,'map.json'),encoding='utf-8'))
    pois=m['pois']; byn={p['n']:p for p in pois}
    def desc(n):
        p=byn.get(n,{}); t=P.PLACES.get(n,{}).get('t',[])
        return p.get('d') or (t[0] if t else '')
    # 소리 명소: 관광지 설명에 '소리'가 나오는 곳만(자료 그대로 인용)
    sound=[]
    for n,v in P.PLACES.items():
        for s in v.get('t',[]):
            if '소리' in s: sound.append({'n':n,'t':s}); break
    # 신양항에서 지도 좌표로 가까운 순(같은 섬)
    h=byn['신양항']; near=[]
    for p in pois:
        if p['n']=='신양항' or p.get('isl')!=h.get('isl'): continue
        near.append((math.hypot(p['x']-h['x'],p['y']-h['y']),p['n']))
    near.sort()
    nearL=[{'n':n,'t':desc(n),'v':byn[n].get('v')} for _,n in near[:5]]
    vil=[{'n':p['n'],'t':desc(p['n'])} for p in pois if p.get('v')=='신양2리']
    return {'sound':sound,'near':nearL,'vil':vil}

CSS='''<style>
#sybot-fab{position:fixed;z-index:30;right:max(14px,env(safe-area-inset-right));bottom:calc(96px + env(safe-area-inset-bottom,0px));display:flex;align-items:center;gap:6px;min-height:48px;padding:0 16px 0 12px;border:0;border-radius:999px;background:#1d4ed8;color:#fff;font:600 15px/1 inherit;font-family:inherit;box-shadow:0 8px 20px rgba(29,78,216,.32);cursor:pointer}
#sybot-fab svg{width:22px;height:22px}
#sybot{position:fixed;z-index:60;inset:0;display:none;flex-direction:column;background:#fff;color:#0f172a;font-family:inherit}
#sybot.open{display:flex}
#sybot header{display:flex;align-items:center;gap:10px;padding:calc(12px + env(safe-area-inset-top,0px)) 16px 12px;border-bottom:1px solid #e3ebfb}
#sybot header b{flex:1;font-size:17px}#sybot header small{display:block;font-weight:400;font-size:12.5px;color:#5b6472}
#sybot header button{min-width:44px;min-height:44px;border:0;border-radius:12px;background:#eef4ff;color:#1d4ed8;font-size:20px;cursor:pointer}
#sybot .log{flex:1;overflow-y:auto;padding:14px 14px 6px;display:flex;flex-direction:column;gap:10px;-webkit-overflow-scrolling:touch}
#sybot .m{max-width:88%;padding:10px 13px;border-radius:16px;font-size:15px;line-height:1.55;word-break:keep-all;overflow-wrap:anywhere;white-space:normal}
#sybot .m.bot{align-self:flex-start;background:#f3f7ff;border:1px solid #e3ebfb;border-top-left-radius:6px}
#sybot .m.me{align-self:flex-end;background:#1d4ed8;color:#fff;border-top-right-radius:6px}
#sybot .m p{margin:0 0 6px}#sybot .m p:last-child{margin-bottom:0}#sybot .m ul{margin:6px 0 2px;padding-left:18px}#sybot .m li{margin:3px 0}
#sybot .m .src{display:block;margin-top:6px;font-size:12.5px;color:#5b6472}
#sybot .m .go{display:inline-flex;align-items:center;min-height:40px;margin-top:8px;padding:0 14px;border:1px solid #bfd3ff;border-radius:999px;background:#fff;color:#1d4ed8;font:600 14px/1 inherit;font-family:inherit;cursor:pointer}
#sybot .chips{display:flex;gap:8px;overflow-x:auto;padding:8px 14px;border-top:1px solid #eef2fa;scrollbar-width:none}
#sybot .chips::-webkit-scrollbar{display:none}
#sybot .chips button{flex:none;min-height:40px;padding:0 14px;border:1px solid #bfd3ff;border-radius:999px;background:#fff;color:#1d4ed8;font:600 14px/1 inherit;font-family:inherit;cursor:pointer;white-space:nowrap}
#sybot form{display:flex;gap:8px;padding:8px 14px calc(10px + env(safe-area-inset-bottom,0px))}
#sybot input{flex:1;min-width:0;min-height:46px;padding:0 14px;border:1px solid #cdd9f3;border-radius:999px;font:16px inherit;font-family:inherit;color:#0f172a;background:#fff}
#sybot form button{min-width:64px;min-height:46px;border:0;border-radius:999px;background:#1d4ed8;color:#fff;font:600 15px/1 inherit;font-family:inherit;cursor:pointer}
@media (min-width:700px){#sybot{inset:auto 24px 24px auto;width:400px;height:min(680px,calc(100vh - 48px));border:1px solid #e3ebfb;border-radius:20px;box-shadow:0 20px 50px rgba(15,23,42,.18);overflow:hidden}}
</style>'''

JS=r'''<script>(function(){
var P=/*PLACES*/null;
function e(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function hm(t){return t.slice(0,2)+':'+t.slice(2)}
function G(){return window.__G}
function L(){return G().D.live}
function ships(){return G().D.ships.filter(function(s){return s.last>='2025'})}
function day(){var g=G();return g.stale()?g.dlabel():'오늘'}
function when(ef){return (+ef.slice(4,6))+'월 '+(+ef.slice(6,8))+'일 '+(ef.slice(8,10)==='12'?'오후':'오전')}
function stText(x){return x.se==='통제'?'운항 통제':x.se==='비운'?'휴항':'정상 운항, '+(x.st==='출항전'?'출항 전':x.st==='운항중'?'운항 중':x.st==='완료'?'도착':(x.st||'예정'))}
function src(){var l=L();return '<span class="src">한국해양교통안전공단 운항 스케줄 · 기상청 자료, '+(+l.fetched.slice(5,7))+'월 '+(+l.fetched.slice(8,10))+'일 '+e(l.fetched.slice(11))+' 받음</span>'}
function staleNote(){var g=G();return g.stale()?'<p><b>주의:</b> 오늘 자료가 아니라 '+e(g.dlabel())+' '+e(g.ftime())+'에 받은 자료입니다. 오늘 운항 여부는 선사 공지로 꼭 확인하세요.</p>':''}
function goBtn(menu,label){return '<button type="button" class="go" data-go="'+menu+'">'+label+'</button>'}
var A={
 ferry:function(){var l=L(),S=l.schedule||[];
  if(!S.length)return staleNote()+'<p>'+day()+' 운항 스케줄을 받지 못했습니다. 선사 공지로 운항 여부를 확인해 주세요.</p>'+goBtn('ferry','운항정보 화면 열기');
  var h=staleNote();
  ships().forEach(function(s){var r=S.filter(function(x){return x.ship===s.name}).sort(function(a,b){return a.t<b.t?-1:1});
   if(!r.length){h+='<p><b>'+e(s.name)+'</b>: '+day()+' 스케줄에 없습니다.</p>';return}
   var ok=r.filter(function(x){return x.se==='정상'}).length;
   h+='<p><b>'+e(s.name)+'</b> ('+e(s.route)+'): '+(ok===r.length?r.length+'편 모두 정상 운항':ok?r.length+'편 중 '+ok+'편 운항':r.length+'편 모두 운항하지 않음')+'</p><ul>'+
    r.map(function(x){return '<li>'+hm(x.t)+' '+e(x.frm)+' → '+e(x.to)+': '+stText(x)+(x.se!=='정상'&&x.why?' (사유: '+e(x.why)+')':'')+'</li>'}).join('')+'</ul>'});
  return h+src()+goBtn('ferry','운항정보 화면 열기')},
 cancel:function(){var l=L(),S=l.schedule||[],F=l.fc||[],h=staleNote();
  var ok=S.filter(function(x){return x.se==='정상'&&x.st!=='완료'}).sort(function(a,b){return a.t<b.t?-1:1});
  h+='<p>배가 뜨지 않을 때는 이렇게 해 보세요.</p><ul>';
  h+='<li><b>정상 운항으로 남은 편</b>: '+(ok.length?ok.map(function(x){return hm(x.t)+' '+e(x.ship)+' '+e(x.frm)+' → '+e(x.to)}).join(', '):'지금 자료에는 정상 운항으로 남은 편이 없습니다.')+'</li>';
  var s=ships()[0],best=null;
  if(s&&F.length){F.forEach(function(f){var p=G().prob(s.pts,(f.wh1+f.wh2)/2,(f.s1+f.s2)/2);if(!best||p<best.p)best={p:p,f:f}});
   h+='<li><b>예보로 본 다음 기회</b>: '+e(s.name)+' 결항 확률이 가장 낮은 때는 '+when(best.f.ef)+'(예보 파고 '+best.f.wh1.toFixed(1)+'~'+best.f.wh2.toFixed(1)+' m, 결항 확률 '+best.p+'%)입니다.</li>'}
  h+='<li><b>출발 전 확인</b>: 운항 여부는 당일 바뀔 수 있으니 출발 전에 선사 공지를 꼭 확인하세요.</li></ul>';
  h+='<p>섬에 머무는 시간이 길어지면 신양2리 명소를 천천히 둘러보는 것도 방법이에요. "신양항 근처 볼거리"를 눌러 보세요.</p>';
  return h+src()+goBtn('ferry','예보와 결항 확률 보기')},
 sea:function(){var l=L(),B=l.buoy,F=l.fc||[],h=staleNote();
  if(B)h+='<p>추자도 해양기상부이 '+e(B.time.slice(11,16))+' 관측으로 파고 <b>'+B.wh.toFixed(1)+' m</b>, 바람 <b>'+B.ws.toFixed(1)+' m/s</b>(순간 '+(B.gst!=null?B.gst.toFixed(1):'-')+' m/s)입니다. '+(B.wh<1?'파도 소리가 잔잔한 시간이에요.':B.wh<2?'파도 소리가 또렷한 시간이에요.':'파도가 거칩니다. 해안 가까이는 피하세요.')+'</p>';
  else h+='<p>지금 추자도 부이 관측값을 받지 못했습니다.</p>';
  if(F[0])h+='<p>기상청 해상예보('+when(F[0].ef)+'): 파고 '+F[0].wh1.toFixed(1)+'~'+F[0].wh2.toFixed(1)+' m, 바람 '+F[0].s1+'~'+F[0].s2+' m/s, '+e(F[0].wf)+'.</p>';
  var w=(l.stations||[]).filter(function(s){return s.warn&&s.warn.indexOf('없음')<0});
  h+='<p>'+(w.length?'해상 특보: '+w.map(function(s){return e(s.name)+' '+e(s.warn)}).join(', '):'제주·완도 해상 특보는 없습니다.')+'</p>';
  return h+src()+goBtn('ferry','기상 정보 자세히 보기')},
 week:function(){var F=L().fc||[],s=ships()[0];
  if(!F.length||!s)return '<p>지금은 해상예보를 받지 못했습니다.</p>';
  return staleNote()+'<p>기상청 해상예보로 계산한 '+e(s.name)+' 결항 확률입니다.</p><ul>'+F.map(function(f){var p=G().prob(s.pts,(f.wh1+f.wh2)/2,(f.s1+f.s2)/2);
   return '<li>'+when(f.ef)+': 파고 '+f.wh1.toFixed(1)+'~'+f.wh2.toFixed(1)+' m, '+e(f.wf)+' → <b>'+p+'%</b>'+(p<15?' (운항 가능성 높음)':p<40?' (주의)':' (결항 가능성 큼)')+'</li>'}).join('')+'</ul>'+
   '<p>예보는 구역 전체 범위라 실제 추자도 바다와 다를 수 있어요.</p>'+src()+goBtn('ferry','예보 화면 열기')},
 sound:function(){var B=L().buoy;
  return '<p>앱의 관광지 자료에서 소리를 들으러 가기 좋은 곳으로 소개된 곳이에요.</p><ul>'+P.sound.map(function(x){return '<li><b>'+e(x.n)+'</b>: '+e(x.t)+'</li>'}).join('')+'</ul>'+
   (B?'<p>지금 파고는 '+B.wh.toFixed(1)+' m라 '+(B.wh<1?'파도 소리가 잔잔할 때입니다.':B.wh<2?'파도 소리가 또렷할 때입니다.':'파도가 거칩니다. 해안 가까이는 피하세요.')+'</p>':'')+
   '<p>사운드스케이프 화면의 "파도 소리 듣기"로 미리 들어 볼 수도 있어요.</p>'+goBtn('map','사운드스케이프 열기')+' '+goBtn('places','관광지 보기')},
 near:function(){return '<p>지도에서 신양항과 가까운 순서로 골랐어요.</p><ul>'+P.near.map(function(x){return '<li><b>'+e(x.n)+'</b>'+(x.v?' ('+e(x.v)+')':'')+(x.t?': '+e(x.t):'')+'</li>'}).join('')+'</ul>'+
   '<p>신양2리 명소: '+P.vil.map(function(x){return e(x.n)}).join(', ')+'. 그중 대왕산은 이장님이 꼽은 대표 명소입니다.</p>'+goBtn('places','관광지 화면 열기')}
};
var Q=[['ferry','오늘 배 떠요?'],['cancel','결항이면 어떻게 해요?'],['sea','지금 바다 상태는?'],['week','며칠 뒤에도 배 괜찮을까요?'],['sound','소리 명소 추천해 줘'],['near','신양항 근처 볼거리']];
var K=[[/결항|취소|못\s*가|안\s*뜨|대안/,'cancel'],[/내일|모레|며칠|주말|예보|다음/,'week'],[/소리|파도\s*소리|몽돌|힐링/,'sound'],[/근처|볼거리|관광|명소|구경|가볼|대왕산|신양항/,'near'],[/바다|파도|파고|바람|날씨|기상|특보/,'sea'],[/배|운항|여객선|떠|시간표|스케줄|산타모니카|송림/,'ferry']];
var box,log;
function add(html,who){var d=document.createElement('div');d.className='m '+who;d.innerHTML=html;log.appendChild(d);log.scrollTop=log.scrollHeight;return d}
function ask(k,label){add(e(label),'me');var h;try{h=A[k]()}catch(err){h='<p>답을 만들지 못했습니다. 잠시 뒤 다시 눌러 주세요.</p>'}add(h,'bot')}
function free(t){t=t.trim();if(!t)return;for(var i=0;i<K.length;i++)if(K[i][0].test(t)){var k=K[i][1];add(e(t),'me');add(A[k](),'bot');return}
  add(e(t),'me');add('<p>그 질문에는 아직 답을 준비하지 못했어요. 이 안내봇은 앱에 있는 운항·기상·관광지 자료로만 답합니다. 아래 질문 중에서 골라 주세요.</p>','bot')}
function go(menu){close();var b=document.querySelector('.bottom-nav button[data-menu="'+menu+'"]');if(b)b.click();else{location.hash=menu}}
function open(){box.classList.add('open');fab.setAttribute('aria-expanded','true');if(!log.children.length)add('<p>안녕하세요, 신양愛소리 안내봇이에요. 앱에 있는 실시간 운항·기상 자료와 관광지 정보로 답해 드려요. 아래 질문을 눌러 보세요.</p>','bot');setTimeout(function(){box.querySelector('.chips button').focus()},50)}
function close(){box.classList.remove('open');fab.setAttribute('aria-expanded','false')}
var fab=document.createElement('button');fab.id='sybot-fab';fab.type='button';fab.setAttribute('aria-haspopup','dialog');fab.setAttribute('aria-expanded','false');
fab.innerHTML='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/></svg>물어보기';
box=document.createElement('div');box.id='sybot';box.setAttribute('role','dialog');box.setAttribute('aria-label','신양愛소리 안내봇');
box.innerHTML='<header><b>신양愛소리 안내봇<small>앱 안의 자료로만 답해요</small></b><button type="button" aria-label="닫기">✕</button></header><div class="log" aria-live="polite"></div><div class="chips">'+Q.map(function(q){return '<button type="button" data-q="'+q[0]+'">'+q[1]+'</button>'}).join('')+'</div><form><input type="text" placeholder="예: 내일 배 괜찮아요?" aria-label="질문 입력" enterkeyhint="send"><button type="submit">보내기</button></form>';
log=box.querySelector('.log');
fab.onclick=open;box.querySelector('header button').onclick=close;
box.querySelector('.chips').onclick=function(ev){var b=ev.target.closest('button');if(b)ask(b.dataset.q,b.textContent)};
log.onclick=function(ev){var b=ev.target.closest('[data-go]');if(b)go(b.dataset.go)};
box.querySelector('form').onsubmit=function(ev){ev.preventDefault();var i=this.querySelector('input');free(i.value);i.value=''};
document.addEventListener('keydown',function(ev){if(ev.key==='Escape'&&box.classList.contains('open'))close()});
function mount(){document.body.appendChild(fab);document.body.appendChild(box)}
if(document.body)mount();else document.addEventListener('DOMContentLoaded',mount);
window.__sybot={ask:function(k){var q=Q.filter(function(x){return x[0]===k})[0];open();ask(k,q?q[1]:k)},free:function(t){open();free(t)}};
})();</script>'''

def apply(t):
    js=JS.replace('/*PLACES*/null',json.dumps(_places(),ensure_ascii=False,separators=(',',':')))
    return t.rstrip()+'\n'+CSS+'\n'+js+'\n'
