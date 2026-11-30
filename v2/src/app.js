/* 신양愛소리 v2. 자료(D 운항·바다, M 지도, P 장소 설명, G 길)는 build.py가 채운다. */
(function(){
'use strict';
var D=/*D*/null,M=/*M*/null,P=/*P*/null,G=/*G*/null,GEO=/*GEO*/null;
var LIVE_URLS=['https://raw.githubusercontent.com/CyberJun777/CHUJACHUJA/main/data/live.json','https://raw.githubusercontent.com/CyberJun777/CHUJACHUJA/HEAD/data/live.json'];
var KEY='sinyang.live';
var $=function(id){return document.getElementById(id)};
function esc(v){return String(v==null?'':v).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function store(k,v){try{if(v===undefined)return localStorage.getItem(k);localStorage.setItem(k,v);return true}catch(e){return null}}

/* ───── 자료 검사와 날짜 ───── */
function num(v){return typeof v==='number'&&isFinite(v)}
function valid(L){try{
  if(!L||typeof L.fetched!=='string'||!/^\d{4}-\d\d-\d\d \d\d:\d\d$/.test(L.fetched))return false;
  if(typeof L.date!=='string'||!/^\d{8}$/.test(L.date))return false;
  if(!Array.isArray(L.stations)||!L.stations.length||!Array.isArray(L.schedule))return false;
  if(!L.stations.every(function(s){return typeof s.name==='string'&&typeof s.time==='string'&&num(s.wind)&&num(s.gust10)}))return false;
  if(!L.schedule.every(function(s){return typeof s.t==='string'&&typeof s.ship==='string'&&typeof s.frm==='string'&&typeof s.to==='string'}))return false;
  if(L.buoy&&!(typeof L.buoy.time==='string'&&num(L.buoy.wh)&&num(L.buoy.ws)&&num(L.buoy.gst)))return false;
  if(L.fc&&!(Array.isArray(L.fc)&&L.fc.every(function(f){return typeof f.fc==='string'&&typeof f.ef==='string'&&num(f.wh1)&&num(f.wh2)&&num(f.s1)&&num(f.s2)})))return false;
  return true}catch(e){return false}}
(function(){try{var L=JSON.parse(store(KEY));if(valid(L)&&L.fetched>D.live.fetched)D.live=L}catch(e){}})();
function kday(){return new Date(Date.now()+9*3600e3).toISOString().slice(0,10).replace(/-/g,'')}
function isStale(){return String(D.live.date||'')!==kday()}
function dlabel(){var d=String(D.live.date||'');return d.length===8?(+d.slice(4,6))+'월 '+(+d.slice(6))+'일':'지난 날'}
function ftime(){return String(D.live.fetched||'').slice(11)||'시각 모름'}
function hm(t){return t.slice(0,2)+':'+t.slice(2)}
function f1(v){return v<-90?'–':v.toFixed(1)}
// 받침에 따라 이/가를 고른다 (송림블루오션이, 산타모니카가)
function iga(w){var c=w.charCodeAt(w.length-1);return w+(c>=0xAC00&&c<=0xD7A3&&(c-0xAC00)%28?'이':'가')}
function eun(w){var c=w.charCodeAt(w.length-1);return w+(c>=0xAC00&&c<=0xD7A3&&(c-0xAC00)%28?'은':'는')}

/* ───── 결항 확률: 과거에 파고·풍속이 비슷했던 날 가운데 통제된 날의 비율 (v1과 같은 식) ───── */
var RW=0.3,RS=1.5;
function near(pts,w,s){var sc=pts.map(function(p){return [Math.pow((p[0]-w)/RW,2)+Math.pow((p[1]-s)/RS,2),p]});
  var n=sc.filter(function(a){return a[0]<=1});
  if(n.length<25){sc.sort(function(a,b){return a[0]-b[0]});n=sc.slice(0,25)}
  return n.map(function(a){return a[1]})}
function prob(pts,w,s){var nb=near(pts,w,s);return Math.round(nb.filter(function(p){return p[2]}).length/nb.length*100)}
function tone(p){return p<15?'ok':p<40?'warn':'bad'}

/* ───── 배 한 척의 오늘 상태 (스케줄 사실) ───── */
function shipState(s){
  var r=(D.live.schedule||[]).filter(function(x){return x.ship===s.name}),n=r.length;
  function c(k){return r.filter(function(x){return x.se===k}).length}
  var ok=c('정상'),ct=c('통제'),of=c('비운'),why=[];
  r.forEach(function(x){if(x.why&&why.indexOf(x.why)<0)why.push(x.why)});
  var cls,st,txt;
  if(!n){cls='';st='편성 없음';txt='운항 스케줄에 없습니다'}
  else if(ok===n){cls='ok';st='운항';txt=n+'편 모두 정상 운항'}
  else if(ct===n){cls='bad';st='통제';txt=n+'편 모두 통제'}
  else if(of===n){cls='';st='휴항';txt=n+'편 모두 쉽니다'}
  else if(ok){cls='warn';st='일부 운항';txt=n+'편 중 '+ok+'편 운항'+(ct?', '+ct+'편 통제':'')+(of?', '+of+'편 휴항':'')}
  else{cls='bad';st='운항 안 함';txt=n+'편 중 '+ct+'편 통제, '+of+'편 휴항'}
  return {r:r,n:n,ok:ok,ct:ct,of:of,cls:cls,st:st,txt:txt,why:why}}

/* ───── 배 한 척의 판정. 순서: 오늘 결항 → 오늘 운항 → 운항 마침 → 관측값 없음 → 지난 자료 → 확률 ───── */
function verdict(s){
  var L=D.live,B=L.buoy,stale=isStale(),o={pct:null,tone:'ok',cls:''};
  var w=B?B.wh:null,ws=B?Math.round(B.ws*2)/2:null,nb=B?near(s.pts,w,ws):[],n=nb.length,c=nb.filter(function(p){return p[2]}).length,p=n?Math.round(c/n*100):null;
  var basis=n?'파고와 풍속이 지금과 비슷했던 과거 <b>'+n+'일</b> 가운데 <b>'+c+'일</b>에 '+esc(iga(s.name))+' 통제됐습니다.':'';
  var r=(L.schedule||[]).filter(function(x){return x.ship===s.name}),rest=r.filter(function(x){return x.st!=='완료'});
  var shut=!stale&&rest.length&&!rest.some(function(x){return x.se==='정상'});
  var sail=!stale&&rest.length&&rest.every(function(x){return x.se==='정상'});
  var done=!stale&&r.length&&!rest.length&&r.every(function(x){return x.se==='정상'});
  o.n=n;o.c=c;o.w=w;o.ws=ws;
  if(shut){
    var why=[];rest.forEach(function(x){if(x.why&&why.indexOf(x.why)<0)why.push(x.why)});
    var all=rest.length===r.length,ct=rest.filter(function(x){return x.se==='통제'}).length;
    o.cls='bad';o.label='오늘 결항';
    o.basis='오늘 '+(all?r.length+'편 모두':'남은 '+rest.length+'편 모두')+' '+(ct===rest.length?'통제됐습니다':ct?'통제 또는 휴항입니다':'운항하지 않습니다')+(why.length?' (사유: '+esc(why.join(', '))+')':'')+'. 운항 스케줄 '+ftime()+' 기준입니다.';
    o.advice='오늘은 이 배를 탈 수 없습니다. 선사에 다음 운항을 확인하고, 숙소 연박이나 다른 배편을 준비하세요.';
  }else if(sail){
    o.label='오늘 운항합니다';o.pct=p;
    o.basis='오늘 '+(rest.length===r.length?r.length+'편이 모두':'남은 '+rest.length+'편이 모두')+' 정상 운항으로 올라 있습니다. 운항 스케줄 '+ftime()+' 기준입니다.'+(basis?' '+basis:'');
    if(p!==null&&p>=40)o.cls='warn';
    o.advice=p===null||p<15?'예정대로 움직이셔도 좋습니다. 출발 전에 선사 공지만 한 번 확인하세요.'
      :p<40?'지금은 운항합니다. 바다가 나빠질 수 있으니 출발 전에 선사 공지를 한 번 더 확인하세요.'
      :'지금은 운항하지만 바다가 거칩니다. 비슷한 날 통제된 적이 많으니 터미널로 가기 전에 선사 공지를 꼭 다시 확인하세요.';
  }else if(done){
    o.label='오늘 운항을 마쳤습니다';
    o.basis='오늘 '+r.length+'편이 모두 정상 운항을 마쳤습니다. 운항 스케줄 '+ftime()+' 기준입니다.';
    o.advice='오늘 남은 배편은 없습니다. 아래 예보는 내일부터 참고하세요.';
  }else if(!B){
    o.cls='none';o.label='지금은 확률을 낼 수 없습니다';
    o.basis='추자도 해양기상부이의 파고·풍속 값을 받지 못했습니다.';
    o.advice='선사 공지로 운항 여부를 확인하세요. 관측값이 들어오면 확률을 다시 보여 드립니다.';
  }else{
    o.pct=p;o.cls=p<15?'':p<40?'warn':'bad';
    o.label=p<15?'운항 가능성이 높습니다':p<40?'결항에 대비하세요':'결항 가능성이 높습니다';
    o.advice=p<15?'예정대로 움직이셔도 좋습니다. 출발 전에 선사 공지만 한 번 확인하세요.'
      :p<40?'돌아가는 배는 하루 여유를 두고, 숙소에 연박이 되는지 미리 물어 두세요.'
      :'배가 뜨지 않을 가능성이 큽니다. 일정을 미루거나 다음 날 첫 배를 알아보세요.';
    if(stale){o.cls='none';o.label=dlabel()+' 바다 기준 '+p+'%';o.basis=basis+' 오늘 자료를 받지 못해 '+dlabel()+' '+ftime()+'에 받은 값으로 냈습니다.';o.advice='지난 자료로 낸 참고 값입니다. 오늘 운항 여부는 선사 공지로 확인하세요.'}
    else if(rest.length){var okn=rest.filter(function(x){return x.se==='정상'}).length;o.basis='오늘 남은 '+rest.length+'편 가운데 '+okn+'편만 정상 운항으로 올라 있습니다. '+basis}
    else o.basis=basis;
  }
  return o}

/* ───── 홈 ───── */
function renderHome(){
  var L=D.live,B=L.buoy,stale=isStale(),has=L.schedule&&L.schedule.length,st=D.ships.map(shipState);
  var A=$('homeAnswer');A.className='answer';
  var kd=kday();$('homeDay').textContent=(+kd.slice(4,6))+'월 '+(+kd.slice(6))+'일 · 추자도 신양2리';
  var sailing=D.ships.filter(function(_,i){return st[i].ok>0});
  if(stale){A.textContent='오늘 운항 자료를 아직 받지 못했습니다';A.classList.add('dim')}
  else if(!has){A.textContent='운항 스케줄을 받지 못했습니다';A.classList.add('dim')}
  else if(!sailing.length){A.textContent='오늘은 배가 다니지 않습니다';A.classList.add('bad')}
  else if(sailing.length===D.ships.length&&st.every(function(a){return a.ok===a.n}))A.textContent='오늘 배가 다닙니다';
  else if(sailing.length===1)A.textContent='오늘은 '+sailing[0].name+'만 다닙니다';
  else A.textContent='오늘 일부 배편만 다닙니다';
  var hs=$('homeStale');hs.hidden=!stale&&has;
  hs.textContent=stale?dlabel()+' '+ftime()+'에 받은 자료입니다. 오늘 운항 여부는 선사 공지로 확인하세요.':'선사 공지로 운항 여부를 확인하세요.';
  $('homeShips').innerHTML=has?D.ships.map(function(s,i){var a=st[i];
    return '<li><div class="grow"><b>'+esc(s.name)+'</b><small>'+(stale?dlabel()+' ':'')+esc(a.txt)+(a.why.length?' · '+esc(a.why.join(', ')):'')+'</small></div><span class="pill '+a.cls+'">'+a.st+'</span></li>'}).join(''):'';
  $('seaNums').innerHTML=B?'<div><b>'+f1(B.wh)+'<i>m</i></b><span>파고</span></div><div><b>'+f1(B.ws)+'<i>m/s</i></b><span>바람</span></div><div><b>'+esc(B.time.slice(11))+'</b><span>'+(stale?dlabel()+' 관측':'관측 시각')+'</span></div>':'';
  $('seaLine').textContent=!B?'추자도 바다 관측값을 받지 못했습니다.':B.wh<1?'잔잔합니다. 파도 소리가 낮게 깔리는 시간입니다.':B.wh<2?'파도가 또렷합니다. 몽돌 구르는 소리가 잘 들리는 시간입니다.':'파도가 거칩니다. 바닷가 가까이는 피하세요.';
  // 물결 한 줄: 파고가 높을수록 크게, 바람이 셀수록 촘촘하고 빠르게
  var wh=B?Math.max(0,B.wh):0.5,ws=B?Math.max(0,B.ws):3,amp=Math.max(2.5,Math.min(18,wh*7)),len=Math.max(80,200-ws*8),d='M0 22';
  len=800/Math.round(800/len);
  for(var x=0;x<=1600;x+=6)d+=' L'+x+' '+(22+amp*Math.sin(x/len*6.2832)).toFixed(1);
  $('wave').innerHTML='<g><path d="'+d+'"/></g>';$('wave').style.setProperty('--dur',Math.max(5,14-ws*.5)+'s');
  var dw=P['대왕산'],n=M.pois.filter(function(p){return p.v}).length;
  $('homeShot').innerHTML=(dw&&dw.ph?'<img src="'+dw.ph[1].s+'" alt="'+esc(dw.ph[1].a)+'">':'')+'<span>소리 지도 열기<small>대왕산, 장작평사를 비롯한 신양2리 명소 '+n+'곳</small></span>';
}

/* ───── 바다 소리: 현재 파고·바람 값으로 만든다(녹음 아님) ───── */
var ac=null,gain=null,lp=null,lg=null,sounding=false;
function listenLabel(){var b=$('listen');b.textContent=sounding?'바다 소리 끄기':'지금 바다 소리 듣기';b.setAttribute('aria-pressed',String(sounding))}
function tuneSound(){if(!ac)return;var B=D.live.buoy,wh=B?Math.max(.2,B.wh):.6,ws=B?Math.max(0,B.ws):3;
  lp.frequency.value=600+Math.min(1400,ws*90);lg.gain.value=Math.min(.34,.1+wh*.09)}
$('listen').onclick=function(){
  try{
    if(!ac){ac=new (window.AudioContext||window.webkitAudioContext)();
      var n=ac.sampleRate*4,buf=ac.createBuffer(1,n,ac.sampleRate),d=buf.getChannelData(0),l=0;
      for(var i=0;i<n;i++){l=0.985*l+0.015*(Math.random()*2-1);d[i]=l*9}
      var src=ac.createBufferSource();src.buffer=buf;src.loop=true;
      lp=ac.createBiquadFilter();lp.type='lowpass';
      gain=ac.createGain();gain.gain.value=0;
      var lfo=ac.createOscillator();lg=ac.createGain();lfo.frequency.value=0.11;
      var swell=ac.createGain();swell.gain.value=0.36;lfo.connect(lg);lg.connect(swell.gain);
      src.connect(lp);lp.connect(swell);swell.connect(gain);gain.connect(ac.destination);src.start();lfo.start()}
    tuneSound();sounding=!sounding;ac.resume();gain.gain.linearRampToValueAtTime(sounding?1:0,ac.currentTime+0.8);listenLabel();
  }catch(e){this.textContent='이 기기에서는 소리를 낼 수 없습니다'}
};

/* ───── 뱃길 ───── */
var ship=0,DIR={N:'북',NE:'북동',E:'동',SE:'남동',S:'남',SW:'남서',W:'서',NW:'북서',NNE:'북북동',ENE:'동북동',ESE:'동남동',SSE:'남남동',SSW:'남남서',WSW:'서남서',WNW:'서북서',NNW:'북북서'};
D.ships.forEach(function(s,i){var b=document.createElement('button');b.textContent=s.name;b.onclick=function(){ship=i;renderFerry()};$('ships').appendChild(b)});
$('ships').style.setProperty('--n',D.ships.length);
function pill(s){var c=s.se==='통제'?'bad':s.se==='비운'?'':s.st==='완료'?'ok':s.st==='운항중'?'go':'';
  var t=s.se==='통제'?'통제':s.se==='비운'?'휴항':s.st==='출항전'?'출항 전':s.st==='운항중'?'운항 중':s.st;
  return '<span class="pill '+c+'">'+esc(t)+'</span>'}
function renderFerry(){
  var L=D.live,s=D.ships[ship],stale=isStale(),v=verdict(s);
  $('fetched').textContent=(+L.fetched.slice(5,7))+'월 '+(+L.fetched.slice(8,10))+'일 '+ftime()+' 자료';
  var fs=$('ferryStale');fs.hidden=!stale;fs.textContent='오늘 자료가 아닙니다. '+dlabel()+' '+ftime()+'에 받은 자료이며, 지금 바다와 다를 수 있습니다.';
  [].forEach.call($('ships').children,function(b,i){b.setAttribute('aria-pressed',String(i===ship))});
  $('verdict').className='verdict '+v.cls;
  $('vRoute').textContent=s.route+' · '+s.kind;
  $('vLabel').textContent=v.label;
  var m=$('vMeter');m.hidden=v.pct===null||v.cls==='none';
  if(v.pct!==null){m.style.color='var(--'+(v.pct<15?'blue':v.pct<40?'amber':'red')+')';m.querySelector('i').style.setProperty('--p',v.pct+'%');$('vPct').textContent=v.pct+'%'}
  $('vBasis').innerHTML=v.basis;$('vAdvice').textContent=v.advice;
  // 오늘 편성
  var mine=L.schedule.filter(function(x){return x.ship===s.name});
  $('schedHead').textContent=dlabel()+' '+s.name+' 배편';
  $('sched').innerHTML=mine.length?mine.map(function(x){return '<li><time>'+hm(x.t)+'</time><div class="grow"><span>'+esc(x.frm)+' → '+esc(x.to)+'</span>'+(x.why?'<small>'+esc(x.why)+'</small>':'')+'</div>'+pill(x)+'</li>'}).join('')
    :'<li><div class="grow"><small>'+(L.schedule.length?'이날 운항 스케줄에 이 배가 없습니다.':'운항 스케줄을 받지 못했습니다. 선사 공지를 확인하세요.')+'</small></div></li>';
  // 예보와 확률
  var F=L.fc||[];$('fcSec').hidden=!F.length;
  if(F.length){var WD=['일','월','화','수','목','금','토'];
    $('fcHead').textContent='앞으로의 예보와 '+s.name+' 결항 확률';
    $('fc').innerHTML=F.map(function(f){var y=+f.ef.slice(0,4),mo=+f.ef.slice(4,6),da=+f.ef.slice(6,8),pm=f.ef.slice(8,10)==='12';
      var p=prob(s.pts,(f.wh1+f.wh2)/2,(f.s1+f.s2)/2),hi=prob(s.pts,f.wh2,f.s2);
      return '<li><span class="d">'+mo+'/'+da+' '+WD[new Date(y,mo-1,da).getDay()]+'<small>'+(pm?'오후':'오전')+'</small></span><div class="grow"><span class="num">파고 '+f.wh1.toFixed(1)+'~'+f.wh2.toFixed(1)+' m</span><small class="num">바람 '+f.s1+'~'+f.s2+' m/s · '+esc(f.wf||'')+(hi>p+9?' · 예보 상단이면 '+hi+'%':'')+'</small></div><span class="p '+tone(p)+'">'+p+'%</span></li>'}).join('');
    var t0=F[0].fc;$('fcNote').textContent='기상청 제주도북부앞바다 해상예보('+(+t0.slice(4,6))+'월 '+(+t0.slice(6,8))+'일 '+t0.slice(8,10)+'시 발표)의 파고·풍속 범위 가운데 값으로 계산했습니다. 구역 전체 예보라 추자도 관측값과 다를 수 있습니다.'}
  // 지금 바다
  var no=[];L.stations.forEach(function(x){(x.notices||[]).forEach(function(n){if(no.indexOf(n)<0)no.push(n)})});
  var jw=no.filter(function(n){return n.indexOf('제주도앞바다')>=0||n.indexOf('제주도북부앞바다')>=0}).map(function(n){return n.split(':')[0].trim()});
  $('warnLine').textContent=jw.length?'제주도앞바다에 '+jw.join(', ')+'가 내려져 있습니다.':'제주도앞바다에 해상 특보가 없습니다.';
  $('warnLine').style.color=jw.length?'var(--red)':'';
  var h='',f0=F[0],B=L.buoy;
  if(B)h+='<dt>추자도 부이</dt><dd class="num">파고 '+f1(B.wh)+' m · 바람 '+f1(B.ws)+' m/s (순간 '+f1(B.gst)+') · '+esc(B.time.slice(11))+'</dd>';
  if(f0){var d1=DIR[f0.w1]||f0.w1,d2=DIR[f0.w2]||f0.w2;h+='<dt>예보</dt><dd class="num">파고 '+f0.wh1.toFixed(1)+'~'+f0.wh2.toFixed(1)+' m · '+esc(d1)+(d2&&d2!==d1?'→'+esc(d2):'')+'풍 '+f0.s1+'~'+f0.s2+' m/s · '+esc(f0.wf||'')+'</dd>'}
  L.stations.forEach(function(x){h+='<dt>'+esc(x.name)+'</dt><dd class="num">바람 '+x.wind.toFixed(1)+' m/s · 순간 최대 '+x.gust10.toFixed(1)+' m/s</dd>'});
  $('seaKv').innerHTML=h;
  $('seaNote').textContent='터미널 바람은 '+L.stations[0].time.slice(11)+' 무렵 한국해양교통안전공단 관측값입니다.'+(B?'':' 추자도 부이 값은 받지 못했습니다.');
  if($('proof').open)renderProof();
}
function cssv(n){return getComputedStyle(document.documentElement).getPropertyValue(n).trim()}
function renderProof(){
  var s=D.ships[ship],B=D.live.buoy,w=B?B.wh:null,ws=B?Math.round(B.ws*2)/2:null;
  $('howText').textContent='추자도 부이의 파고와 풍속이 지금과 비슷했던 과거 날짜를 모으고, 그 가운데 '+iga(s.name)+' 통제된 날의 비율을 확률로 씁니다. 비슷한 날이 25일보다 적으면 가장 가까운 25일을 씁니다.';
  $('scHead').textContent=s.name+' 운항일 '+s.pts.length.toLocaleString()+'일의 파고·풍속';
  var c=$('scatter'),g=c.getContext('2d'),W=c.width,H=c.height,Lf=84,R=20,T=16,B2=74;
  var X=function(v){return Lf+(v/5)*(W-Lf-R)},Y=function(v){return H-B2-(v/20)*(H-T-B2)};
  g.clearRect(0,0,W,H);g.font='500 26px '+cssv('--font');g.lineWidth=1;g.strokeStyle=cssv('--line');g.fillStyle=cssv('--muted');
  for(var i=0;i<=5;i++){g.beginPath();g.moveTo(X(i),T);g.lineTo(X(i),H-B2);g.stroke();g.textAlign='center';g.fillText(i,X(i),H-B2+32)}
  for(var j=0;j<=20;j+=5){g.beginPath();g.moveTo(Lf,Y(j));g.lineTo(W-R,Y(j));g.stroke();g.textAlign='right';g.fillText(j,Lf-10,Y(j)+9)}
  g.textAlign='center';g.fillText('파고 (m)',(Lf+W-R)/2,H-8);
  g.save();g.translate(28,(T+H-B2)/2);g.rotate(-Math.PI/2);g.fillText('풍속 (m/s)',0,0);g.restore();
  [0,1].forEach(function(k){g.fillStyle=k?cssv('--red'):'#9DB1E8';g.globalAlpha=k?0.8:0.6;
    s.pts.forEach(function(p){if(p[2]===k){g.beginPath();g.arc(X(Math.min(5,p[0])),Y(Math.min(20,p[1])),4.2,0,7);g.fill()}})});
  g.globalAlpha=1;
  if(w!==null){g.strokeStyle=cssv('--ink');g.lineWidth=3;g.beginPath();g.ellipse(X(w),Y(ws),(RW/5)*(W-Lf-R),(RS/20)*(H-T-B2),0,0,7);g.stroke();g.fillStyle=cssv('--ink');g.beginPath();g.arc(X(w),Y(ws),6,0,7);g.fill()}
  // 하루씩 빼놓고 나머지로 확률을 낸 뒤 실제 결과와 맞춰 본다
  if(!s.acc){var Pt=s.pts,Rr=Pt.map(function(p,i){var o=Pt.slice(0,i).concat(Pt.slice(i+1)),nb=near(o,p[0],p[1]);return [nb.filter(function(q){return q[2]}).length/nb.length,p[2]]});
    s.acc={n:Rr.length,ok:Rr.filter(function(r){return (r[0]>=.5)===!!r[1]}).length,miss:Rr.filter(function(r){return r[1]&&r[0]<.15}).length,
      bins:[[0,.05],[.05,.15],[.15,.4],[.4,.7],[.7,1.01]].map(function(b){var x=Rr.filter(function(r){return r[0]>=b[0]&&r[0]<b[1]});return [b,x.length,x.filter(function(r){return r[1]}).length]})}}
  $('acc').innerHTML='<tr><th>앱이 낸 확률</th><th>날짜 수</th><th>통제된 날</th><th>실제 비율</th></tr>'+s.acc.bins.map(function(b){return b[1]?'<tr><td>'+Math.round(b[0][0]*100)+'~'+Math.min(100,Math.round(b[0][1]*100))+'%</td><td>'+b[1]+'일</td><td>'+b[2]+'일</td><td><b>'+(b[2]/b[1]*100).toFixed(1)+'%</b></td></tr>':''}).join('');
  $('accNote').textContent='과거 '+s.acc.n+'일을 하루씩 빼놓고 나머지 날짜만으로 확률을 낸 뒤, 그날 실제 결과와 견주었습니다. 50%를 기준으로 가르면 '+(s.acc.ok/s.acc.n*100).toFixed(1)+'%의 날이 맞았습니다. 15% 미만으로 봤는데 통제된 날도 '+s.acc.miss+'일 있었습니다. 안개나 오후에 갑자기 나빠진 날처럼 파고·풍속만으로는 알 수 없는 경우입니다.';
  var rates=s.dayrate.map(function(a){return a[0]?a[1]/a[0]*100:0}),mx=Math.max(40,Math.max.apply(null,rates)),mo=new Date().getMonth();
  $('months').innerHTML=rates.map(function(r,i){return '<div'+(i===mo?' class="now"':'')+'><em>'+Math.round(r)+'</em><i style="height:'+(r/mx*70)+'%"></i>'+(i+1)+'월</div>'}).join('');
  $('facts').textContent=s.first.slice(0,7).replace('-','년 ')+'월부터 '+s.last.slice(0,7).replace('-','년 ')+'월까지 '+eun(s.name)+' '+s.sail.toLocaleString()+'편이 편성됐고, 그중 '+s.ctrl.toLocaleString()+'편('+(s.ctrl/s.sail*100).toFixed(1)+'%)이 기상으로 통제됐습니다.';
}
$('proof').addEventListener('toggle',function(){if(this.open)renderProof()});

/* ───── 지도 ───── */
var CN={'항구':'항구','전망':'전망·등대','산':'산','해변':'해변','유적':'유적'};
var Z={sy:[520,440,300,270],all:[0,0,M.w,M.h],ha:[430,200,570,520],sang:[70,40,300,270]},zoom='sy',vb=Z.sy.slice(),sel=Math.max(0,M.pois.findIndex(function(p){return p.n==='대왕산'})),anim=null;
function ll(p){return [GEO.LAT1-p.y/GEO.K,GEO.LON0+p.x/(GEO.C*GEO.K)]}
function xy(lat,lon){return [(lon-GEO.LON0)*GEO.C*GEO.K,(GEO.LAT1-lat)*GEO.K]}
function desc(p){return p.isl+'도 · '+CN[p.c]+(p.ele?' · 해발 '+Math.round(+p.ele)+' m':'')+(p.approx?' · 위치 추정':'')}
function unit(){var b=$('mapBox'),W=b.clientWidth||350,H=b.clientHeight||315;return Math.max(vb[2]/W,vb[3]/H)}
function marks(){
  var k=unit(),ppu=1/k,R=Math.max(6.5,Math.min(12,6.5+(ppu-.35)/.25*5.5)),s='';
  if(ppu>.5)M.vil.forEach(function(v){s+='<text x="'+v.x+'" y="'+(v.y+22*k)+'" text-anchor="middle" font-size="'+(12.5*k)+'" fill="'+'var(--muted)'+'" font-weight="500">'+esc(v.n)+'</text>'});
  if(vb[2]>800)s+='<text x="250" y="335" text-anchor="middle" font-size="'+(15*k)+'" font-weight="800" fill="var(--ink-2)">상추자도</text><text x="850" y="580" text-anchor="middle" font-size="'+(15*k)+'" font-weight="800" fill="var(--ink-2)">하추자도</text>';
  var order=M.pois.map(function(_,i){return i}).filter(function(i){return i!==sel});order.push(sel);
  order.forEach(function(i){var p=M.pois[i],on=i===sel,r=(on?R+3:R)*k,fill=on?'var(--ink)':p.v?'var(--blue)':'var(--bg)',tx=on||p.v?'#fff':'var(--blue)';
    s+='<g class="mk" tabindex="0" role="button" aria-label="'+esc(p.n)+'" data-i="'+i+'"><circle cx="'+p.x+'" cy="'+p.y+'" r="'+r+'" fill="'+fill+'" stroke="'+(on||p.v?'#fff':'var(--blue)')+'" stroke-width="'+((on?2.5:1.8)*k)+'"'+(p.approx?' stroke-dasharray="'+(3.5*k)+' '+(2.5*k)+'"':'')+'/>'+
      '<text x="'+p.x+'" y="'+(p.y+(on?R+3:R)*.36*k)+'" text-anchor="middle" font-size="'+((on?R+3:R)*1.02*k)+'" font-weight="800" fill="'+tx+'" style="pointer-events:none">'+(i+1)+'</text></g>'});
  var p=M.pois[sel],w=(p.n.length*14.5+22)*k,x=Math.min(Math.max(p.x-w/2,vb[0]+6*k),vb[0]+vb[2]-w-6*k),y=p.y-50*k<vb[1]?p.y+22*k:p.y-50*k;
  s+='<g style="pointer-events:none"><rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+(28*k)+'" rx="'+(14*k)+'" fill="var(--ink)"/><text x="'+(x+w/2)+'" y="'+(y+19*k)+'" text-anchor="middle" font-size="'+(14*k)+'" font-weight="700" fill="#fff">'+esc(p.n)+'</text></g>';
  return s+routeSvg()+dotSvg()}
function drawMap(){
  var k=unit(),box=$('mapBox'),svg=box.firstChild;
  if(!svg){box.innerHTML='<svg role="group" aria-label="추자도 지도와 관광지 위치" preserveAspectRatio="xMidYMid meet"><rect x="-500" y="-500" width="2000" height="1900" fill="var(--sea)"/>'+
    '<path d="'+M.land+'" fill="var(--land)" stroke="var(--shore)" stroke-linejoin="round" id="mLand"/>'+
    '<path d="'+M.pier+'" fill="none" stroke="var(--shore)" id="mPier"/>'+
    '<path d="'+M.road+'" fill="none" stroke="var(--road)" stroke-linecap="round" stroke-linejoin="round" id="mRoad"/>'+
    '<path d="'+M.trail+'" fill="none" stroke="var(--trail)" stroke-linecap="round" id="mTrail" opacity=".55"/><g id="mMarks"></g></svg>';svg=box.firstChild}
  svg.setAttribute('viewBox',vb.join(' '));
  $('mLand').setAttribute('stroke-width',1.2*k);$('mPier').setAttribute('stroke-width',1.6*k);$('mRoad').setAttribute('stroke-width',1.6*k);
  var t=$('mTrail');t.setAttribute('stroke-width',1.8*k);t.setAttribute('stroke-dasharray',(.1*k)+' '+(4.5*k));
  $('mMarks').innerHTML=marks();
}
function calm(){return window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches}
function setZoom(z){zoom=z;[].forEach.call($('zoom').children,function(b){b.setAttribute('aria-pressed',String(b.dataset.z===z))});
  var a=vb.slice(),b=Z[z],t0=null;cancelAnimationFrame(anim);
  if(calm()||$('v-map').hidden){vb=b.slice();drawMap();return}
  (function step(ts){if(t0===null)t0=ts;var u=Math.min(1,(ts-t0)/420),e=1-Math.pow(1-u,4);vb=a.map(function(v,i){return v+(b[i]-v)*e});drawMap();if(u<1)anim=requestAnimationFrame(step)})(performance.now())}
function renderPicked(){
  var p=M.pois[sel],e=P[p.n]||{},g=ll(p),n=encodeURIComponent(p.n);
  $('picked').innerHTML='<div class="picked-top"><span class="no'+(p.v?'':' o')+'">'+(sel+1)+'</span><div><b>'+esc(p.n)+(p.v?'<span class="tag">'+esc(p.v)+'</span>':'')+'</b><span class="sub">'+esc(desc(p))+'</span></div></div>'+
    (p.d?'<p class="lead">'+esc(p.d)+'</p>':'')+(e.snd?'<p class="sub">들리는 소리: '+esc(e.snd)+'</p>':'')+
    '<div class="btns"><a class="btn" href="#place-'+(sel+1)+'">자세히 보기</a><a class="btn line" href="https://map.kakao.com/link/to/'+n+','+g[0].toFixed(6)+','+g[1].toFixed(6)+'" target="_blank" rel="noopener">카카오맵 길찾기</a></div>';
  geoMsg()}
function pickPlace(i,fromList){sel=i;var p=M.pois[i];if(fromList){var z=p.v?'sy':p.isl==='상추자'?'sang':'ha';if(z!==zoom){zoom=z;vb=Z[z].slice();[].forEach.call($('zoom').children,function(b){b.setAttribute('aria-pressed',String(b.dataset.z===z))})}}
  if(!$('v-map').hidden)drawMap();renderPicked()}
// 표시점이 작으니 24px 안쪽을 누르면 가장 가까운 표시점을 고른다
function nearMark(e){var best=null,bd=24*24;[].forEach.call($('mapBox').querySelectorAll('.mk circle'),function(c){var r=c.getBoundingClientRect(),dx=r.left+r.width/2-e.clientX,dy=r.top+r.height/2-e.clientY,d=dx*dx+dy*dy;if(d<bd){bd=d;best=c.parentNode}});return best}
function mapPick(e){var g=e.target.closest&&e.target.closest('[data-i]');if(!g&&e.type==='click')g=nearMark(e);if(!g)return;
  if(e.type==='keydown'){if(e.key!=='Enter'&&e.key!==' ')return;e.preventDefault()}pickPlace(+g.dataset.i)}
$('mapBox').addEventListener('click',mapPick);$('mapBox').addEventListener('keydown',mapPick);
$('zoom').addEventListener('click',function(e){var b=e.target.closest('button');if(b)setZoom(b.dataset.z)});

/* ───── 내 위치와 걷는 길 (동의한 뒤에만, 기기 밖으로 보내지 않는다) ───── */
var me=null,watch=null,geoOn=false,agreed=false,RT=null,AD=null,NX=null,NY=null,routePts=null;
function inside(){return me&&me.lat>GEO.LAT0-0.005&&me.lat<GEO.LAT1+0.005&&me.lon>GEO.LON0-0.005&&me.lon<GEO.LON1+0.005}
function gprep(){if(AD)return;var n=G.p.length/2,i;NX=new Float64Array(n);NY=new Float64Array(n);AD=[];
  for(i=0;i<n;i++){NX[i]=G.p[2*i]/10;NY[i]=G.p[2*i+1]/10;AD.push([])}
  for(i=0;i<G.e.length;i+=2){var a=G.e[i],b=G.e[i+1],w=Math.hypot(NX[a]-NX[b],NY[a]-NY[b]);AD[a].push(b,w);AD[b].push(a,w)}}
function gnear(x,y){var b=-1,bd=1e18;for(var i=0;i<NX.length;i++){var d=(NX[i]-x)*(NX[i]-x)+(NY[i]-y)*(NY[i]-y);if(d<bd){bd=d;b=i}}return b}
function gpath(s,t){var n=NX.length,Ds=new Float64Array(n).fill(Infinity),F=new Int32Array(n).fill(-1),H=[[0,s]];Ds[s]=0;
  function up(i){while(i>0){var j=(i-1)>>1;if(H[j][0]<=H[i][0])break;var q=H[i];H[i]=H[j];H[j]=q;i=j}}
  function dn(i){for(;;){var l=2*i+1,r=l+1,m=i;if(l<H.length&&H[l][0]<H[m][0])m=l;if(r<H.length&&H[r][0]<H[m][0])m=r;if(m===i)break;var q=H[i];H[i]=H[m];H[m]=q;i=m}}
  while(H.length){var top=H[0],last=H.pop();if(H.length){H[0]=last;dn(0)}var d=top[0],u=top[1];if(d>Ds[u])continue;if(u===t)break;
    var a=AD[u];for(var k=0;k<a.length;k+=2){var v=a[k],nd=d+a[k+1];if(nd<Ds[v]){Ds[v]=nd;F[v]=u;H.push([nd,v]);up(H.length-1)}}}
  if(!isFinite(Ds[t]))return null;var out=[];for(var v2=t;v2!==-1;v2=F[v2])out.push(v2);return out.reverse()}
function calcRoute(){RT=null;routePts=null;if(!geoOn||!inside())return;gprep();
  var p=M.pois[sel],a=xy(me.lat,me.lon),b=[p.x,p.y],r=gpath(gnear(a[0],a[1]),gnear(b[0],b[1]));if(!r)return;
  var pts=[a].concat(r.map(function(k){return [NX[k],NY[k]]})).concat([b]),Ln=0;
  for(var k=1;k<pts.length;k++)Ln+=Math.hypot(pts[k][0]-pts[k-1][0],pts[k][1]-pts[k-1][1]);
  RT=Ln*GEO.MU;routePts=pts}
function routeSvg(){calcRoute();if(!routePts)return '';var k=unit(),d=routePts.map(function(q,i){return (i?'L':'M')+q[0].toFixed(1)+' '+q[1].toFixed(1)}).join('');
  return '<g style="pointer-events:none"><path d="'+d+'" fill="none" stroke="#fff" stroke-width="'+(7*k)+'" stroke-linecap="round" stroke-linejoin="round"/><path d="'+d+'" fill="none" stroke="var(--blue)" stroke-width="'+(3.5*k)+'" stroke-linecap="round" stroke-linejoin="round"/></g>'}
function dotSvg(){if(!geoOn||!inside())return '';var q=xy(me.lat,me.lon),k=unit(),r=Math.max(12*k,Math.min(60,(me.acc||30)*GEO.K/111320/GEO.C));
  return '<g style="pointer-events:none"><circle cx="'+q[0]+'" cy="'+q[1]+'" r="'+r+'" fill="var(--blue)" opacity=".16"/><circle cx="'+q[0]+'" cy="'+q[1]+'" r="'+(7*k)+'" fill="var(--blue)" stroke="#fff" stroke-width="'+(2.5*k)+'"/></g>'}
function fm(m){return m<1000?Math.round(m/10)*10+' m':(m/1000).toFixed(1)+' km'}
function km(a,b,c,d){var R=6371,r=Math.PI/180,x=(d-b)*r*Math.cos((a+c)/2*r),y=(c-a)*r;return R*Math.sqrt(x*x+y*y)}
function say(t){var m=$('meMsg');m.textContent=t;m.hidden=!t}
function geoMsg(){if(!geoOn)return;if(!me){say('위치를 찾고 있습니다…');return}
  var p=M.pois[sel],g=ll(p),d=km(me.lat,me.lon,g[0],g[1]);
  if(inside())say(RT!=null?'파란 선이 '+p.n+'까지 가는 길입니다. 약 '+fm(RT)+', 걸어서 '+Math.max(1,Math.round(RT/1000*15))+'분쯤 걸립니다. 오르막은 더 걸립니다.':'파란 점이 지금 계신 곳입니다. '+p.n+'까지 곧게 약 '+fm(d*1000)+'입니다.');
  else say('지금 추자도 밖에 계셔서 지도에는 표시하지 않습니다. '+p.n+'까지 약 '+Math.round(d)+' km입니다.')}
function geoStop(t){geoOn=false;if(watch!=null&&navigator.geolocation)navigator.geolocation.clearWatch(watch);watch=null;$('me').setAttribute('aria-pressed','false');RT=null;routePts=null;say(t||'');drawMap()}
function geoStart(){if(!navigator.geolocation){say('이 기기에서는 위치를 확인할 수 없습니다.');return}
  geoOn=true;$('me').setAttribute('aria-pressed','true');geoMsg();
  watch=navigator.geolocation.watchPosition(function(p){me={lat:p.coords.latitude,lon:p.coords.longitude,acc:p.coords.accuracy};drawMap();geoMsg()},
    function(e){geoStop(e.code===1?'위치 권한이 꺼져 있습니다. 휴대폰 설정에서 이 앱의 위치 권한을 켜 주세요.':'위치를 찾지 못했습니다. 잠시 뒤 다시 눌러 주세요.')},
    {enableHighAccuracy:true,maximumAge:15000,timeout:20000})}
$('me').onclick=function(){if(geoOn){geoStop();return}if(agreed){geoStart();return}
  var a=$('askBox');if(a.firstChild)return;
  a.innerHTML='<div class="ask" role="dialog" aria-label="위치 정보 이용 동의"><p><b>위치 정보를 쓸까요?</b><br>지도에 지금 계신 곳을 표시하고 관광지까지 길을 그리는 데만 씁니다. 휴대폰 밖으로 보내거나 저장하지 않으며, 단추를 다시 누르면 멈춥니다.</p><div class="btns"><button class="btn" id="askOk">동의하고 내 위치 보기</button><button class="btn line" id="askNo">취소</button></div></div>';
  $('askOk').focus();$('askOk').onclick=function(){agreed=true;a.innerHTML='';geoStart()};$('askNo').onclick=function(){a.innerHTML=''}};

/* ───── 관광지 ───── */
function renderList(){
  var groups=[['신양2리',function(p){return !!p.v}],['하추자도',function(p){return !p.v&&p.isl==='하추자'}],['상추자도',function(p){return !p.v&&p.isl==='상추자'}]],h='';
  groups.forEach(function(g){var first=true;M.pois.forEach(function(p,i){if(!g[1](p))return;var e=P[p.n]||{};
    h+='<li>'+(first?'':'')+'<button data-i="'+i+'">'+(e.ph?'<img class="th" src="'+e.ph[0].s+'" alt="">':'<span class="no'+(p.v?'':' o')+'" style="margin:0 11px">'+(i+1)+'</span>')+
      '<span class="grow">'+(first?'<span class="group">'+g[0]+'</span>':'')+'<b>'+esc(p.n)+'</b><small>'+CN[p.c]+(p.ele?' · 해발 '+Math.round(+p.ele)+' m':'')+(p.approx?' · 위치 추정':'')+'</small></span><i class="chev"></i></button></li>';first=false})});
  $('plist').innerHTML=h;$('placeCount').textContent=M.pois.length+'곳';}
$('plist').addEventListener('click',function(e){var b=e.target.closest('button');if(b)location.hash='place-'+(+b.dataset.i+1)});
var BACK='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg>';
function renderPlace(i){
  var p=M.pois[i],e=P[p.n]||{},g=ll(p),n=encodeURIComponent(p.n),at=g[0].toFixed(6)+','+g[1].toFixed(6),h='';
  h+='<div class="bar"><a class="link back" href="#places">'+BACK+'관광지</a></div>';
  if(e.ph)h+='<div class="photos'+(e.ph.length>1?' many':'')+'">'+e.ph.map(function(q){return '<figure><img src="'+q.s+'" alt="'+esc(q.a)+'"><figcaption>'+esc(q.a)+' · 사진 한국관광공사</figcaption></figure>'}).join('')+'</div>';
  h+='<section><h1 class="title">'+esc(p.n)+(p.v?'<span class="tag">'+esc(p.v)+'</span>':'')+'</h1>';
  if(e.info)h+='<dl class="kv">'+e.info.map(function(r){return '<dt>'+esc(r[0])+'</dt><dd>'+esc(r[1])+'</dd>'}).join('')+(e.snd?'<dt>들리는 소리</dt><dd>'+esc(e.snd)+'</dd>':'')+'</dl>';
  h+='</section>';
  if(e.t)h+='<section class="prose">'+e.t.map(function(x){return '<p>'+esc(x)+'</p>'}).join('')+'</section>';
  h+='<section><div class="btns"><button class="btn" id="toMap">지도에서 보기</button><a class="btn line" href="https://map.kakao.com/link/to/'+n+','+at+'" target="_blank" rel="noopener">카카오맵 길찾기</a>'+
    (e.vj?'<a class="btn line" href="'+esc(e.vj)+'" target="_blank" rel="noopener">비짓제주에서 사진 보기</a>':'')+'</div>'+
    (p.approx?'<p class="note">이곳은 위치가 추정이라 길찾기는 근처까지 안내합니다.</p>':'')+
    (e.src?'<p class="note">자료: '+esc(e.src.join(', '))+'</p>':'')+'</section>';
  $('v-place').innerHTML=h;
  $('toMap').onclick=function(){pickPlace(i,true);location.hash='map'};
}

/* ───── 화면 이동 ───── */
var VIEWS=['home','map','ferry','places','place','info'];
function route(){
  var h=location.hash.slice(1),m=/^place-(\d+)$/.exec(h),v=m?'place':h,idx=m?+m[1]-1:-1;
  if(m&&!M.pois[idx])v='places';
  if(VIEWS.indexOf(v)<0||(v==='place'&&!m))v='home';
  VIEWS.forEach(function(k){$('v-'+k).hidden=k!==v});
  var tab=v==='place'?'places':v==='info'?'home':v;
  [].forEach.call(document.querySelectorAll('.tabs a'),function(a){if(a.dataset.tab===tab)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current')});
  if(v==='place')renderPlace(idx);
  if(v==='map'){[].forEach.call($('zoom').children,function(b){b.setAttribute('aria-pressed',String(b.dataset.z===zoom))});drawMap();renderPicked()}
  if(v==='ferry')renderFerry();
  window.scrollTo(0,0);
}
addEventListener('hashchange',route);
function renderAll(){renderHome();renderFerry();tuneSound()}

/* ───── 새 자료 받기: 열 때와 다시 화면에 나올 때. 받으면 그 자리에서 다시 그린다. ───── */
var lastTry=0,busy=false;
function get(u){var c=window.AbortController?new AbortController():null,t=setTimeout(function(){c&&c.abort()},8000);
  return fetch(u+'?t='+Date.now(),{cache:'no-store',signal:c?c.signal:undefined}).then(function(r){clearTimeout(t);return r.ok?r.json():null}).catch(function(){clearTimeout(t);return null})}
function check(){var now=Date.now();if(busy||now-lastTry<10*60e3||!window.fetch)return;lastTry=now;busy=true;
  Promise.all(LIVE_URLS.map(get)).then(function(rs){busy=false;
    var got=rs.filter(valid).sort(function(a,b){return a.fetched<b.fetched?1:-1})[0];
    if(got&&got.fetched>D.live.fetched){D.live=got;store(KEY,JSON.stringify(got));renderAll()}})}
window.__liveCheck=check;
document.addEventListener('visibilitychange',function(){if(!document.hidden)check()});

/* ───── 시작 화면: 파란 점이 낱말을 한 줄씩 밀어 낸다. 열 때마다, 약 2.6초, 누르면 닫힌다. ───── */
function splash(){
  var NAME='신양愛소리',ROWS=[['파도','#3B82F6'],['바람','#2563EB'],['뱃길','#1E3A8A'],[NAME,'#1D4FD7']];
  var s=document.createElement('div');s.id='splash';s.setAttribute('role','img');s.setAttribute('aria-label','파도, 바람, 뱃길. '+NAME+', 추자도 신양2리의 바다 소리와 뱃길');
  s.innerHTML='<div class="sp-stack" aria-hidden="true">'+ROWS.map(function(r){return '<div class="sp-row" style="--c:'+r[1]+'"><span class="sp-clip"><span class="sp-word">'+r[0]+'</span></span></div>'}).join('')+'<p class="sp-sub">추자도 신양2리의 바다 소리와 뱃길</p></div>';
  document.body.appendChild(s);
  var stack=s.querySelector('.sp-stack'),rows=[].slice.call(s.querySelectorAll('.sp-row')),sub=s.querySelector('.sp-sub');
  var dot=document.createElement('span');dot.className='sp-dot';rows[0].appendChild(dot);
  var opened=[],gone=false,timers=[];
  function size(){var w=0;rows.forEach(function(r){w=Math.max(w,r.querySelector('.sp-word').offsetWidth)});stack.style.width=Math.ceil(Math.max(w+dot.offsetWidth,sub.offsetWidth))+'px';
    opened.forEach(function(i){rows[i].querySelector('.sp-clip').style.width=rows[i].querySelector('.sp-word').offsetWidth+'px'})}
  function later(f,ms){timers.push(setTimeout(function(){if(!gone)f()},ms))}
  function close(){if(gone)return;gone=true;timers.forEach(clearTimeout);s.classList.add('out');setTimeout(function(){if(s.parentNode)s.parentNode.removeChild(s)},320)}
  function open(i){rows[i].appendChild(dot);opened.push(i);var c=rows[i].querySelector('.sp-clip');c.offsetWidth;c.style.width=rows[i].querySelector('.sp-word').offsetWidth+'px'}
  s.addEventListener('click',close);size();
  if(calm()){dot.classList.add('on');rows.forEach(function(_,i){open(i)});sub.classList.add('on');later(close,1400);return}
  var t=50;later(function(){dot.classList.add('on')},t);t+=250;
  rows.forEach(function(_,i){later(function(){open(i)},t);t+=i<rows.length-1?420:220});
  later(function(){sub.classList.add('on')},t);t+=800;later(close,t);
  if(document.fonts&&document.fonts.ready)document.fonts.ready.then(function(){if(!gone)size()});
}

listenLabel();renderList();renderHome();route();
try{splash()}catch(e){}
check();
})();
