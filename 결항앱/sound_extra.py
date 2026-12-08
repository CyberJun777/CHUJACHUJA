# 2026-12-01 v1.7 시안: 소리를 주인공으로, 뱃길은 조연으로 (교수님 피드백 "사운드스케이프와 관련이 부족하다" 대응).
# 완성된 단일 HTML(v1.6) 위에 덧붙인다. 원래 자료·계산·ID는 바꾸지 않는다. 아직 mkguide.py에는 연결하지 않았다(도양님 확인 전).
#   사용: python3 sound_extra.py 입력.html 출력.html [최신 live.json]
# 넣는 것
#  1) 첫 화면 "지금 추자 소리": 추자도 해양기상부이 실측 파고·풍속을 소리 세기와 녹음 조건으로 풀어 보여 준다.
#  2) 소리 지도: 장소마다 "이곳의 소리"(자료로 확인된 것과 짐작을 구분), 지금 조건, 현장 녹음 자리(아직 파일 없음).
#  3) 배가 쉬는 날: "섬에 하루 더 머무는 날" 카드. 기상 악화면 해안으로 보내지 않는다.
#  4) 발표용: 2026-11-17 실제 자료(두 척 모두 기상 악화로 쉼)로 결항일 화면을 볼 수 있다. window.__SY_DEMO='1117' 또는 이용안내의 단추.
# 규칙: 가짜 녹음·후기·사진 없음. 소리 설명은 부이 실측값, 보퍼트 풍력 계급, 환경부 소음·진동 공정시험기준(풍속 2 m/s 이상 방풍망, 5 m/s 초과 측정 불가),
#       기존 장소 설명의 출처에서만. 마이크로 잰 값이 아니라는 점을 화면에 적는다.
import json, sys

# 2026-11-17 22:10에 받은 실제 자료(깃허브/data/live.json 그날 사본). 두 척 모두 기상 악화로 운항하지 않은 날.
DEMO1117 = r'''{"stations":[{"name":"제주여객선터미널","time":"2026-11-17T22:00","wind":5.5,"dir":33.3,"gust1":7.2,"gust10":10.2,"max":11.3,"oper":"좋음","sick":"매우나쁨","warn":"특보 없음","notices":["풍랑주의보 : 남해서부서쪽먼바다, 제주도남쪽바깥먼바다, 제주도남서쪽안쪽먼바다"]},{"name":"제주항 서방파제","time":"2026-11-17T22:10","wind":7.5,"dir":12.9,"gust1":8.5,"gust10":8.5,"max":14.8,"oper":"좋음","sick":"매우나쁨","warn":"특보 없음","notices":["풍랑주의보 : 남해서부서쪽먼바다, 제주도남쪽바깥먼바다, 제주도남서쪽안쪽먼바다"]},{"name":"완도여객선터미널","time":"2026-11-17T22:04","wind":2.2,"dir":12.2,"gust1":5.1,"gust10":6.8,"max":7.7,"oper":"좋음","sick":"매우나쁨","warn":"특보 없음","notices":["풍랑주의보 : 남해서부서쪽먼바다, 제주도남쪽바깥먼바다, 제주도남서쪽안쪽먼바다"]}],"schedule":[{"t":"0800","ship":"산타모니카","frm":"진도","to":"제주","rt":"진도상추자-제주","se":"비운","st":"출항전","why":"기상악화"},{"t":"0800","ship":"송림블루오션","frm":"제주","to":"완도","rt":"제주추자도-완도","se":"통제","st":"출항전","why":"기상악화"},{"t":"1100","ship":"산타모니카","frm":"제주","to":"진도","rt":"진도상추자-제주","se":"비운","st":"출항전","why":"기상악화"},{"t":"1330","ship":"산타모니카","frm":"진도","to":"제주","rt":"진도상추자-제주","se":"비운","st":"출항전","why":"기상악화"},{"t":"1340","ship":"송림블루오션","frm":"완도","to":"제주","rt":"제주추자도-완도","se":"통제","st":"출항전","why":"기상악화"},{"t":"1620","ship":"산타모니카","frm":"제주","to":"진도","rt":"진도상추자-제주","se":"비운","st":"출항전","why":"기상악화"}],"date":"20261117","fetched":"2026-11-17 22:10","buoy":{"time":"2026-11-17T22:00","wh":1.8,"wd":341.0,"ws":9.8,"gst":12.0,"tw":19.6},"fc":[{"fc":"202611171700","ef":"202611171200","w1":"W","w2":"NW","s1":8.0,"s2":12.0,"wh1":1.0,"wh2":2.0,"wf":"흐리고 가끔 비"},{"fc":"202611171700","ef":"202611180000","w1":"NW","w2":"N","s1":9.0,"s2":13.0,"wh1":1.5,"wh2":2.5,"wf":"흐리고 가끔 비"},{"fc":"202611171700","ef":"202611181200","w1":"NW","w2":"N","s1":10.0,"s2":14.0,"wh1":2.0,"wh2":3.0,"wf":"흐리고 가끔 비"},{"fc":"202611171700","ef":"202611190000","w1":"NW","w2":"N","s1":10.0,"s2":15.0,"wh1":2.0,"wh2":3.5,"wf":"구름많고 한때 비"},{"fc":"202611171700","ef":"202611191200","w1":"NW","w2":"N","s1":10.0,"s2":15.0,"wh1":2.0,"wh2":3.5,"wf":"흐리고 한때 비"},{"fc":"202611171700","ef":"202611200000","w1":"NW","w2":"N","s1":10.0,"s2":15.0,"wh1":2.0,"wh2":3.5,"wf":"흐리고 가끔 비"}]}'''

CSS = r'''<style id="sx-css">
/* v1.7 소리 중심. 흰 배경에 파란 포인트, 의미 색(빨강·주황)은 경고에만. */
.home-intro.sx{padding:22px 20px 6px}
.sx-card{margin:10px 16px 0;padding:18px;border:1px solid var(--line);border-radius:18px;background:var(--surface);display:flex;flex-direction:column;gap:12px}
.sx-card h2,.sx-card h3{margin:0;letter-spacing:-.02em;word-break:keep-all}
.sx-card h2{font-size:22px;line-height:1.35}.sx-card h3{font-size:16px;line-height:1.4}
.sx-card p{margin:0;font-size:15px;line-height:1.6;word-break:keep-all}
.sx-m{display:grid;grid-template-columns:44px 74px minmax(0,1fr);gap:10px;align-items:center}
.sx-m>b{font-size:15px}.sx-m>span{font-size:14.5px;line-height:1.45;word-break:keep-all}
.sx-m>span small{display:block;color:var(--muted);font-size:13px}
.sx-bars{display:flex;align-items:flex-end;gap:4px;height:34px}
.sx-bars i{flex:1;border-radius:3px;background:var(--none)}
.sx-bars i.on{background:var(--sea)}
.sx-bars i:nth-child(1){height:30%}.sx-bars i:nth-child(2){height:47%}.sx-bars i:nth-child(3){height:64%}.sx-bars i:nth-child(4){height:82%}.sx-bars i:nth-child(5){height:100%}
@media (prefers-reduced-motion:no-preference){.sx-bars i.on{transform-origin:bottom;animation:sxb 1.6s ease-in-out infinite alternate}.sx-bars i.on:nth-child(2){animation-delay:.2s}.sx-bars i.on:nth-child(3){animation-delay:.4s}.sx-bars i.on:nth-child(4){animation-delay:.6s}.sx-bars i.on:nth-child(5){animation-delay:.8s}}
@keyframes sxb{from{transform:scaleY(.72)}to{transform:scaleY(1)}}
.sx-rec{padding:12px 14px;border-radius:12px;background:var(--sea-soft);color:var(--ink)}
.sx-rec b{color:var(--sea)}
.sx-rec.no{background:var(--warn-soft,#fff3dd)}.sx-rec.no b{color:var(--warn)}
.sx-slot{display:flex;gap:12px;align-items:center;padding:12px 14px;border:1.5px dashed var(--line);border-radius:12px;color:var(--muted)}
.sx-slot .ic{flex:none;width:38px;height:38px;border-radius:50%;display:grid;place-items:center;border:1.5px dashed var(--line);font-size:14px}
.sx-slot b{display:block;color:var(--ink);font-size:14.5px}.sx-slot small{display:block;font-size:13px;line-height:1.5;word-break:keep-all}
.sx-go{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:8px}
.sx-go button{width:100%;min-height:56px;display:grid;grid-template-columns:minmax(0,1fr) auto;gap:2px 10px;align-items:center;text-align:left;padding:10px 14px;border:1px solid var(--line);border-radius:12px;background:var(--surface);color:var(--ink);font:inherit;cursor:pointer}
.sx-go button b{font-size:15.5px}.sx-go button small{grid-column:1;color:var(--muted);font-size:13.5px;line-height:1.45;word-break:keep-all}
.sx-go button em{grid-row:1/span 2;grid-column:2;font-style:normal;color:var(--sea);font-weight:700;font-size:14px;white-space:nowrap}
.sx-note{margin:0;color:var(--muted);font-size:13px;line-height:1.55;word-break:keep-all}
.sx-stay{border-color:transparent;background:var(--sea-soft)}
.sx-stay ul{margin:0;padding-left:18px;font-size:15px;line-height:1.65;word-break:keep-all}
.sx-stay li{margin:3px 0}
.sx-stay .warn{color:var(--bad);font-weight:700}
.sx-two{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.sx-two button{min-height:48px;border-radius:12px;font:inherit;font-weight:700;font-size:15px;cursor:pointer;padding:8px 10px;word-break:keep-all}
.sx-two .a{border:0;background:var(--hero);color:#fff}.sx-two .b{border:1px solid var(--line);background:var(--surface);color:var(--sea)}
.home-now .sx-k{color:var(--sea);font-size:13px;font-weight:700;letter-spacing:.02em}
/* 소리 지도: 장소 카드의 "이곳의 소리" */
.sx{grid-column:1/-1;margin-top:12px;min-width:0;display:flex;flex-direction:column;gap:10px;padding:14px;border-radius:14px;background:var(--polish-surface-soft,#f5f8fd)}
.pick .sx h3,.sx h3{margin:0;font-size:15px;color:var(--sea);letter-spacing:0}
.pick .sx p,.sx p{margin:0;font-size:15px;line-height:1.6;word-break:keep-all;grid-column:auto}
.pick .sx span,.sx span{font-size:inherit;color:inherit}
.sx .tag{display:inline-block;margin-left:6px;padding:2px 8px;border-radius:999px;font-size:12px!important;font-weight:700;vertical-align:1px;white-space:nowrap}
.sx .tag.ok{background:var(--sea-soft);color:var(--sea)!important}.sx .tag.q{background:var(--none);color:var(--muted)!important}
.pick .sx b,.sx b{font-size:inherit;line-height:inherit}
.pick .sx small,.sx small{color:var(--muted);font-size:13px;line-height:1.5}
.sx .sx-slot{background:var(--surface)}
.plist small .sx-b{color:var(--sea);font-weight:700}
.plist button:not(.px-hasth)>i{grid-row:1/span 2}.plist button:not(.px-hasth)>span{grid-column:2}.plist button:not(.px-hasth)>small{grid-column:2;text-align:left}
body.sx-demo-on .live-stale{display:none}
#sx-listen-note{margin:8px 0 0}
.sx-safe{margin:0;padding:10px 14px;border-radius:12px;background:var(--sea-soft);color:var(--ink);font-size:14.5px;line-height:1.55;word-break:keep-all}
.sx-safe b{color:var(--sea)}
#sx-demo{position:sticky;top:0;z-index:20;display:flex;gap:10px;align-items:center;justify-content:space-between;padding:8px 14px;background:#1d4ed8;color:#fff;font-size:13.5px;line-height:1.4;word-break:keep-all}
#sx-demo button{flex:none;min-height:36px;padding:0 12px;border:1px solid rgba(255,255,255,.7);border-radius:999px;background:transparent;color:#fff;font:inherit;font-weight:700;cursor:pointer}
.sx-demo-btn{width:100%;min-height:48px;margin-top:12px;border:1px solid var(--line);border-radius:12px;background:var(--surface);color:var(--sea);font:inherit;font-weight:700;font-size:15px;cursor:pointer}
</style>'''

JS = r'''<script id="sx-js">(function(){
  var G=window.__G;if(!G)return;
  var $=function(id){return document.getElementById(id)},D=G.D,L=D.live,B=L.buoy||null,DEMO=window.__SY_DEMO_ON||'';
  function esc(v){return String(v==null?'':v).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
  // ── 실측값을 소리 말로 푼다 ──
  // 파도: 앱이 원래 쓰던 구분(1 m, 2 m)을 그대로 쓴다. 마이크로 잰 값이 아니라 파고로 짐작한 세기다.
  function wave(wh){return wh<0.5?{n:1,w:'아주 잔잔',h:'파도 소리가 아주 잔잔한 시간'}:wh<1?{n:2,w:'잔잔',h:'파도 소리가 잔잔한 시간'}:wh<1.5?{n:3,w:'또렷',h:'파도 소리가 또렷하게 들리는 시간'}:wh<2?{n:4,w:'또렷하고 큼',h:'파도 소리가 크게 들리는 시간'}:{n:5,w:'거셈',h:'파도 소리가 거센 시간'}}
  // 바람: 보퍼트 풍력 계급(기상청 풍력 계급표의 육상 상태 설명)
  var BF=[[0.3,'연기가 똑바로 올라가는 고요한 상태'],[1.6,'연기가 날리는 정도의 실바람'],[3.4,'얼굴에 바람이 느껴지고 나뭇잎이 살랑이는 정도'],[5.5,'나뭇잎과 가는 가지가 쉴 새 없이 흔들리는 정도'],[8.0,'먼지가 일고 작은 가지가 흔들리는 정도'],[10.8,'잎이 무성한 작은 나무가 흔들리는 정도'],[13.9,'큰 가지가 흔들리고 전선이 우는 정도'],[17.2,'나무 전체가 흔들리고 바람을 안고 걷기 힘든 정도'],[1e9,'잔가지가 꺾이고 걷기 어려운 정도']];
  function wind(ws){var f=0;while(ws>=BF[f][0])f++;return {f:f,d:BF[f][1],n:f<=2?1:f===3?2:f===4?3:f===5?4:5,w:f<=1?'거의 없음':f===2?'약함':f<=4?'보통':f===5?'셈':'매우 셈'}}
  // 녹음 조건: 환경부 소음·진동 공정시험기준의 측정 조건을 길잡이로 쓴다
  function rec(ws){return ws<2?{k:'ok',t:'방풍망 없이도 녹음하기 좋은 바람입니다.'}:ws<=5?{k:'ok',t:'마이크에 방풍망(윈드스크린)을 씌우면 녹음할 수 있어요.'}:{k:'no',t:'바람 소리가 마이크에 크게 섞여 녹음하기 어려운 날입니다.'}}
  function bars(n){var s='<span class="sx-bars" aria-hidden="true">';for(var i=1;i<=5;i++)s+='<i'+(i<=n?' class="on"':'')+'></i>';return s+'</span>'}
  function otime(){var t=B&&B.time?String(B.time).slice(11,16):'';return t?t+' 관측':''}
  var st=G.stale(),day=st?G.dlabel():'오늘';
  // ── 배 상태 ──
  var ships=D.ships.filter(function(s){return s.last>='2025'}).map(function(s){return s.name}),S=(L.schedule||[]).filter(function(x){return ships.indexOf(x.ship)>=0});
  var normal=S.filter(function(x){return x.se==='정상'}).length,weather=S.filter(function(x){return x.se==='통제'||x.why==='기상악화'}).length;
  var stay=S.length>0&&normal===0,storm=stay&&weather>0,rough=storm||(B&&B.wh>=2);
  // ── 장소별 소리. ok=자료로 확인됨, 아니면 장소 종류로 짐작(현장 확인 전) ──
  var ST='stone',WI='wind',PO='port';
  var SND={'장작평사':{k:ST,ok:1,w:'파도가 몽돌 사이를 드나드는 소리',s:'팀 현장 답사(2026), 「하추자도」 한국민족문화대백과사전',t:'해 뜰 무렵. 이 일대가 해돋이 공원입니다.'},
    '모진이몽돌해변':{k:ST,ok:1,w:'밀려오는 파도에 몽돌이 구르는 소리',s:'한국관광공사 「모진이몽돌해변」'},
    '후포해변':{k:ST,w:'몽돌 해변의 파도 소리'},
    '신양항':{k:PO,w:'배가 드나드는 항구의 소리'},'상추자도항':{k:PO,w:'배가 드나드는 항구의 소리'},'예초리포구':{k:PO,w:'포구의 배와 물결 소리'},
    '대왕산':{k:WI,w:'능선의 바람 소리, 멀리서 올라오는 파도 소리'},'졸복산':{k:WI,w:'능선의 바람 소리'},'석두청산':{k:WI,w:'능선의 바람 소리'},'대왕산 황금길':{k:WI,w:'능선길의 바람 소리'},
    '돈대산':{k:WI,w:'산의 바람 소리'},'추석산':{k:WI,w:'산의 바람 소리'},'봉글레산':{k:WI,w:'산의 바람 소리'},
    '전망바위':{k:WI,w:'바람 소리와 아래에서 올라오는 파도 소리'},'추자도등대':{k:WI,w:'바람 소리와 아래에서 올라오는 파도 소리'},'상추자전망대':{k:WI,w:'바람 소리와 아래에서 올라오는 파도 소리'},'용둠벙전망대':{k:WI,w:'바람 소리와 아래에서 올라오는 파도 소리'}};
  var KN={stone:'몽돌·파도',wind:'바람',port:'항구'};
  function nowLine(k){
    if(k===PO)return S.length?(normal?day+' 배 '+normal+'편이 다닙니다. 배 시각은 운항 정보에서 볼 수 있어요.':day+'은 배가 다니지 않아 항구가 평소보다 조용할 것으로 보입니다.'):'배 운항 자료를 받지 못했습니다.';
    if(!B)return '지금 바다 관측값을 받지 못했습니다.';
    if(k===ST){var w=wave(B.wh);return '파고 '+B.wh.toFixed(1)+' m, 파도 소리 '+w.w+(rough?'. 해안 가까이 내려가지 마세요.':'')}
    var a=wind(B.ws);return '바람 '+B.ws.toFixed(1)+' m/s(보퍼트 '+a.f+'), '+a.d}
  var SLOT='<div class="sx-slot"><span class="ic" aria-hidden="true">▶</span><div><b>현장 녹음 자리</b><small>아직 이곳에서 녹음한 파일이 없습니다. 녹음하면 여기서 바로 들을 수 있게 됩니다.</small></div></div>';

  // ── 1) 첫 화면: 지금 추자 소리 ──
  function goPlace(name){location.hash='map';setTimeout(function(){var bs=document.querySelectorAll('#plist button');for(var i=0;i<bs.length;i++){var n=bs[i].querySelector('span');if(n&&n.textContent===name){bs[i].click();break}}},60)}
  function home(){
    var intro=document.querySelector('.home-intro');if(!intro)return;intro.classList.add('sx');
    if(!B){intro.innerHTML='<span class="section-kicker">지금 추자 소리</span><h2>바다 관측값을 받지 못했습니다</h2><p>소리 지도에서 장소별 소리를 먼저 둘러보세요.</p>';return}
    var w=wave(B.wh),a=wind(B.ws),r=rec(B.ws);
    intro.innerHTML='<span class="section-kicker">'+(st?G.dlabel()+' 추자 소리':'지금 추자 소리')+(otime()?' · '+otime():'')+'</span><h2>'+w.h+'</h2><p>추자도 바다에 떠 있는 관측 장비(부이)의 실측값을 소리로 풀었습니다.</p>';
    var picks=rough?[['신양항','대합실 안쪽에서 멀리 파도 소리 듣기','항구']]:[['장작평사','신양2리 몽돌 해안, 파도가 몽돌 사이를 드나드는 소리','몽돌·파도'],['모진이몽돌해변','파도에 몽돌이 구르는 소리','몽돌·파도']].concat(a.f<=3?[['대왕산','신양2리 능선의 바람 소리','바람']]:[]);
    var c=document.createElement('section');c.className='sx-card';c.id='sxNow';c.setAttribute('aria-label','지금 추자 소리');
    c.innerHTML='<div class="sx-m"><b>파도</b>'+bars(w.n)+'<span>'+w.w+'<small>파고 '+B.wh.toFixed(1)+' m</small></span></div>'+
      '<div class="sx-m"><b>바람</b>'+bars(a.n)+'<span>'+a.w+'<small>'+B.ws.toFixed(1)+' m/s · '+a.d+'</small></span></div>'+
      '<p class="sx-rec'+(r.k==='no'?' no':'')+'"><b>녹음 조건</b> '+r.t+'</p>'+
      '<div class="sx-slot"><span class="ic" aria-hidden="true">dB</span><div><b>마을 소리 센서 자리</b><small>IoT 소리 센서를 달면 이 자리에 실제 소리 크기(dB)가 뜹니다. 아직 센서가 없어 비워 두었습니다.</small></div></div>'+
      '<h3>'+(rough?'이런 날은 안전한 곳에서':'지금 들으러 가기 좋은 곳')+'</h3>'+
      (rough?'<p class="sx-note" style="color:var(--bad);font-weight:700">'+(storm?'기상 악화로 배가 쉬는 날입니다.':'파도가 거칩니다.')+' 해안 가까이는 피하세요.</p>':'')+
      '<ul class="sx-go">'+picks.map(function(p){return '<li><button type="button" data-p="'+esc(p[0])+'"><b>'+esc(p[0])+'</b><small>'+esc(p[1])+'</small><em>'+esc(p[2])+' ›</em></button></li>'}).join('')+'</ul>'+
      '<button type="button" class="cta" id="sxMap">소리 지도 열기</button>'+
      '<p class="sx-note">파고·풍속으로 짐작한 소리 세기입니다. 마이크로 잰 값이 아니고, 부이는 바다 위에 있어 마을 안과 다를 수 있습니다. 바람 설명은 기상청 풍력 계급, 녹음 조건은 환경부 소음 측정 기준(풍속 2 m/s 이상 방풍망, 5 m/s 초과 측정 불가)을 따랐습니다.</p>';
    intro.parentNode.insertBefore(c,intro.nextSibling);
    c.addEventListener('click',function(e){var b=e.target.closest('[data-p]');if(b)goPlace(b.dataset.p);else if(e.target.id==='sxMap')location.hash='map'});
    // 뱃길 카드는 조연으로
    var hn=$('homeNow');if(hn&&!hn.querySelector('.sx-k')){var k=document.createElement('span');k.className='sx-k';k.textContent='소리 여행 안심 정보';hn.insertBefore(k,hn.firstChild)}
    // ── 3) 배가 쉬는 날 ──
    if(stay){var s=document.createElement('section');s.className='sx-card sx-stay';s.id='sxStay';
      var names=ships.join('·'),why=storm?'기상 악화로 '+names+' 모두 운항하지 않습니다.':names+' 모두 운항하지 않는 날입니다.';if(storm){var jo=function(w,a,b){var c=w.charCodeAt(w.length-1);return w+(c>=0xAC00&&c<=0xD7A3&&(c-0xAC00)%28?a:b)},wxs=ships.filter(function(n){return S.some(function(x){return x.ship===n&&(x.se==='통제'||x.why==='기상악화')})}),oth=ships.filter(function(n){return wxs.indexOf(n)<0&&S.some(function(x){return x.ship===n})});if(oth.length)why='기상 악화로 '+jo(wxs.join('·'),'이','가')+' 쉬고, '+oth.map(function(n){var r=S.filter(function(x){return x.ship===n&&x.why})[0];return jo(n,'은','는')+' '+(r?jo(r.why,'으로','로'):'선사 사정으로')}).join(', ')+' 쉽니다.'}
      s.innerHTML='<span class="section-kicker">'+day+'은 배가 쉬는 날</span><h2>섬에 하루 더 머무는 날,<br>이런 소리를 들어 보세요</h2><p>'+why+'</p><ul>'+
        '<li><b>파도</b> 파고 '+B.wh.toFixed(1)+' m, 소리 '+w.w+'. '+(rough?'<span class="warn">해안에는 내려가지 말고</span> 신양항 대합실이나 마을 안쪽에서 멀리서 들으세요.':'장작평사와 모진이몽돌해변에서 몽돌 구르는 소리를 들어 보세요.')+'</li>'+
        '<li><b>바람</b> '+B.ws.toFixed(1)+' m/s, '+a.d+'.</li>'+
        '<li><b>녹음</b> '+r.t+'</li></ul>'+
        '<div class="sx-two"><button type="button" class="a" id="sxStayMap">머물 곳 소리 지도</button><button type="button" class="b" id="sxStayFerry">다음 배 예보</button></div>';
      intro.parentNode.insertBefore(s,intro);
      $('sxStayMap').onclick=function(){location.hash='map'};$('sxStayFerry').onclick=function(){location.hash='ferry'}}
  }

  // ── 2) 소리 지도 ──
  function pick(){var el=$('pick');if(!el||el.querySelector('.sx'))return;var b=el.querySelector('b');if(!b||!b.firstChild)return;
    var name=b.firstChild.nodeValue,e=SND[name],d=document.createElement('div');d.className='sx';
    if(!e)d.innerHTML='<h3>이곳의 소리</h3><p>이곳의 소리는 아직 확인하지 못했습니다. 현장에서 듣고 채우겠습니다.</p>'+SLOT;
    else d.innerHTML='<h3>이곳의 소리 · '+KN[e.k]+'</h3>'+
      '<p>'+esc(e.w)+(e.ok?'<span class="tag ok">자료로 확인</span>':'<span class="tag q">현장 확인 전</span>')+'<br><small>'+(e.ok?'근거: '+esc(e.s):'장소의 종류(해변·산·항구)로 짐작한 소리입니다.')+'</small></p>'+
      '<p><b>'+(st?G.dlabel():'지금')+'</b> '+esc(nowLine(e.k))+'</p>'+
      '<p><b>듣기 좋은 때</b> '+esc(e.t||'사람과 차가 적은 이른 아침과 밤')+'<br><small>'+(e.t?'':'일반적인 녹음 요령이며, 이 장소에서 확인한 내용은 아닙니다.')+'</small></p>'+SLOT+
      (b.querySelector('.vtag')?'<small>신양2리 지점입니다. IoT 소리 센서를 놓으면 실제 소리 크기와 녹음이 이 카드에 올라옵니다(계획).</small>':'');
    var px=el.querySelector('.px');if(px)el.insertBefore(d,px);else el.appendChild(d)}
  function list(){var el=$('plist');if(!el)return;[].forEach.call(el.querySelectorAll('button'),function(b){var n=b.querySelector('span'),s=b.querySelector('small');if(!n||!s||s.querySelector('.sx-b'))return;var e=SND[n.textContent];if(!e)return;var m=document.createElement('span');m.className='sx-b';m.textContent=' · '+KN[e.k]+' 소리';s.appendChild(m)})}
  function mapView(){
    var v=$('view-map');if(!v)return;var t=v.querySelector('h2.vt');if(t)t.textContent='소리 지도';
    var h=$('places');if(h)h.textContent='소리를 들을 곳';
    [].forEach.call(v.querySelectorAll('.hint'),function(x){if(x.textContent.indexOf('다음 단계에서 추가')>=0)x.textContent='지도와 장소 위치는 오픈스트리트맵(© OpenStreetMap contributors)에 등록된 좌표입니다. 장소별 소리는 "자료로 확인"과 "현장 확인 전"으로 나누어 적었고, 현장 녹음은 아직 없습니다.'});
    var li=$('listen');if(li&&!$('sx-listen-note')){var p=document.createElement('p');p.className='sx-note';p.id='sx-listen-note';p.textContent='이 단추의 소리는 컴퓨터로 만든 예시 파도 소리입니다. 추자도에서 녹음한 소리가 아니며, 현장 녹음으로 바꿀 예정입니다.';li.parentNode.insertBefore(p,li.nextSibling)}
    if(window.MutationObserver){['pick','plist'].forEach(function(id){var el=$(id);if(el)new MutationObserver(function(){pick();list()}).observe(el,{childList:true})})}
    pick();list()}

  // ── 운항 정보·이용안내 문구 ──
  function rest(){
    var ns=$('nowsec');if(ns&&!document.querySelector('.sx-safe')){var p=document.createElement('p');p.className='sx-safe';p.innerHTML='<b>소리 여행 안심 정보</b> 배가 뜨는지 미리 보고 소리 여행 일정을 잡으세요.'+(stay?' 배가 쉬는 날에는 소리 지도에서 머무는 하루를 준비할 수 있습니다.':'');ns.parentNode.insertBefore(p,ns)}
    var info=$('view-info');if(info&&!$('sxInfo')){var c=document.createElement('section');c.className='info-card';c.id='sxInfo';
      c.innerHTML='<h3>소리 정보는 이렇게 만듭니다</h3><dl><dt>지금 추자 소리</dt><dd>기상청 추자도 해양기상부이가 잰 파고와 풍속을 소리 세기와 녹음 조건으로 풀어 보여 줍니다. 마이크로 잰 값은 아닙니다.</dd><dt>장소별 소리</dt><dd>자료와 답사로 확인한 소리는 "자료로 확인", 장소 종류로 짐작한 소리는 "현장 확인 전"으로 표시합니다.</dd><dt>현장 녹음과 소리 센서</dt><dd>녹음 파일과 IoT 소리 센서는 아직 없어 자리를 비워 두었습니다. 센서를 달면 실제 소리 크기와 녹음이 그 자리에 올라옵니다.</dd></dl>'+
        (window.__SY_DEMO?'':'<button type="button" class="sx-demo-btn" id="sxDemoBtn">'+(DEMO?'오늘 화면으로 돌아가기':'발표용: 배가 쉰 날 화면 보기 (2026년 11월 17일 실제 자료)')+'</button>');
      var cards=info.querySelectorAll('.info-card');info.insertBefore(c,cards[1]||null);
      var db=$('sxDemoBtn');if(db)db.onclick=function(){try{if(DEMO)sessionStorage.removeItem('sinyang.demo');else sessionStorage.setItem('sinyang.demo','1117');sessionStorage.setItem('sinyang.skipSplash','1')}catch(e){}location.hash='home';location.reload()}}
    if(DEMO&&!$('sx-demo')){document.body.classList.add('sx-demo-on');var d=document.createElement('div');d.id='sx-demo';d.innerHTML='<span>2026년 11월 17일 실제 자료로 보는 화면입니다.</span>'+(window.__SY_DEMO?'':'<button type="button">오늘로</button>');
      var app=document.querySelector('.app');app.insertBefore(d,app.firstChild);var x=d.querySelector('button');if(x)x.onclick=function(){try{sessionStorage.removeItem('sinyang.demo');sessionStorage.setItem('sinyang.skipSplash','1')}catch(e){}location.reload()}}
  }
  try{home()}catch(e){}try{mapView()}catch(e){}try{rest()}catch(e){}
})();</script>'''

ANCHOR = "if(__L&&__L.fetched>D.live.fetched&&__L.stations&&__L.stations.length&&__L.schedule)D.live=__L}catch(e){}"


def apply(html, latest=None):
    assert ANCHOR in html, '자료 불러오는 줄을 찾지 못했습니다'
    add = ''
    if latest:  # 만든 시점의 최신 자료를 담아 둔다(인터넷이 막힌 곳에서도 그 시점 화면이 나온다)
        add += "\n  try{var __B=" + json.dumps(latest, ensure_ascii=False, separators=(',', ':')) + ";if(__B.fetched>D.live.fetched)D.live=__B}catch(e){}"
    add += ("\n  try{var __dm=window.__SY_DEMO||'';try{__dm=__dm||sessionStorage.getItem('sinyang.demo')||''}catch(e){}"
            "if(__dm==='1117'){D.live=" + DEMO1117 + ";window.__SY_DEMO_ON='1117'}}catch(e){}")
    html = html.replace(ANCHOR, ANCHOR + add, 1)
    # 시작 화면: 뱃길 대신 몽돌(소리 세 가지)
    for a, b in [("['뱃길','#1E3A8A']", "['몽돌','#1E3A8A']"), ("'파도, 바람, 뱃길. '", "'파도, 바람, 몽돌. '"),
                 ("추자도 신양2리의 바다 소리와 뱃길", "추자도 신양2리의 소리를 듣는 지도")]:
        assert a in html, a
        html = html.replace(a, b)
    i = html.rindex('</body>')
    return html[:i] + CSS + '\n' + JS + '\n' + html[i:]


if __name__ == '__main__':
    src, dst = sys.argv[1], sys.argv[2]
    latest = json.load(open(sys.argv[3], encoding='utf-8')) if len(sys.argv) > 3 else None
    open(dst, 'w', encoding='utf-8').write(apply(open(src, encoding='utf-8').read(), latest))
    print('ok', dst)
