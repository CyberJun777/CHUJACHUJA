/* 신양愛소리 v2. 자료(D 운항·바다, M 지도, P 장소 설명, G 길)는 build.py가 채운다. */
(function(){
'use strict';
var D=/*D*/null,M=/*M*/null,P=/*P*/null,G=/*G*/null,GEO=/*GEO*/null;
var LIVE_URLS=['https://raw.githubusercontent.com/CyberJun777/CHUJACHUJA/HEAD/data/live.json'];
// 선사 연락처: 2026-11-30에 각 선사 누리집에서 확인한 값
var OP={'산타모니카':{n:'씨월드고속훼리',tel:'1577-3567',hrs:'월~토 09:00~18:00',url:'https://www.seaferry.co.kr/'},'송림블루오션':{n:'송림해운',tel:'064-758-8889',hrs:'',url:'http://slferry.co.kr/'}};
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
// 받은 지 얼마나 됐나. 같은 날이어도 90분이 넘으면 '지금'이라고 하지 않는다.
function ageMin(){var t=Date.parse(String(D.live.fetched||'').replace(' ','T')+':00+09:00');return isFinite(t)?(Date.now()-t)/60e3:1e9}
function isOld(){return !isStale()&&ageMin()>90}
function ageTxt(){var m=Math.round(ageMin()/10)*10,h=Math.floor(m/60),r=m%60;return h<1?m+'분 전':h>=6||!r?Math.round(m/60)+'시간 전':h+'시간 '+r+'분 전'}
// 바다 관측값을 '지금'이라고 불러도 되나: 받은 지 오래됐거나 관측 시각이 2시간 반 넘게 지났으면 아니다
function seaOld(){var B=D.live.buoy;if(isStale()||isOld()||!B)return true;var t=Date.parse(String(B.time).replace(' ','T')+':00+09:00');return isFinite(t)&&Date.now()-t>150*60e3}
// 제주도앞바다에 내려진 해상 특보 이름들
function advis(){var no=[];(D.live.stations||[]).forEach(function(x){(x.notices||[]).forEach(function(n){if(no.indexOf(n)<0)no.push(n)})});
  return no.filter(function(n){return n.indexOf('제주도앞바다')>=0||n.indexOf('제주도북부앞바다')>=0}).map(function(n){return n.split(':')[0].trim()}).filter(function(n,i,a){return a.indexOf(n)===i})}
function ym(x){return x.slice(0,4)+'년 '+(+x.slice(5,7))+'월'}
var ARW='<svg class="arw" viewBox="0 0 16 12" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" role="img" aria-label="에서"><path d="M1 6h13M10 2l4 4-4 4"/></svg>';
function hm(t){return t.slice(0,2)+':'+t.slice(2)}
function f1(v){return v<-90?'–':v.toFixed(1)}
// 받침에 따라 이/가를 고른다 (송림블루오션이, 산타모니카가)
function iga(w){var c=w.charCodeAt(w.length-1);return w+(c>=0xAC00&&c<=0xD7A3&&(c-0xAC00)%28?'이':'가')}
function know(){var h=new Date(Date.now()+9*3600e3).toISOString();return h.slice(11,13)+h.slice(14,16)}
// 말 통일: 날씨로 뜨지 못하면 결항(스케줄의 '통제', 기상 사유로 비운 편), 선사 사정으로 쉬면 휴항
function wx(x){return x.se==='통제'||(x.se!=='정상'&&/기상|풍랑|태풍|안개|강풍|파고|특보/.test(x.why||''))}
function ro(w){var c=w.charCodeAt(w.length-1),j=c>=0xAC00&&c<=0xD7A3?(c-0xAC00)%28:0;return w+(j&&j!==8?'으로':'로')}
function eun(w){var c=w.charCodeAt(w.length-1);return w+(c>=0xAC00&&c<=0xD7A3&&(c-0xAC00)%28?'은':'는')}

/* ───── 결항 확률: 과거에 파고·풍속이 비슷했던 날 가운데 통제된 날의 비율 (v1과 같은 식) ───── */
var RW=0.3,RS=1.5;
function near(pts,w,s){var sc=pts.map(function(p){return [Math.pow((p[0]-w)/RW,2)+Math.pow((p[1]-s)/RS,2),p]});
  var n=sc.filter(function(a){return a[0]<=1});
  if(n.length<25){sc.sort(function(a,b){return a[0]-b[0]});n=sc.slice(0,25)}
  return n.map(function(a){return a[1]})}
function prob(pts,w,s){var nb=near(pts,w,s);return Math.round(nb.filter(function(p){return p[2]}).length/nb.length*100)}
function tone(p){return p<15?'ok':'warn'}
function rfs(){return (parseFloat(getComputedStyle(document.documentElement).fontSize)||16)/16}

/* ───── 배 한 척의 오늘 상태 (스케줄 사실). 홈과 뱃길이 같은 값을 쓴다. ───── */
function shipState(s){
  var r=(D.live.schedule||[]).filter(function(x){return x.ship===s.name}).sort(function(a,b){return a.t<b.t?-1:1}),n=r.length,now=know(),old=isOld();
  // 이미 떠났거나(운항 중·완료), 받은 지 오래된 자료에서 출발 시각이 지난 편은 남은 배로 치지 않는다
  var past=isStale();  // 지난 날 자료는 그날의 기록으로만 읽는다
  function gone(x){return !past&&x.se==='정상'&&(x.st==='완료'||x.st==='운항중'||(old&&x.t<now))}
  var rest=r.filter(function(x){return !gone(x)&&!(x.se!=='정상'&&x.st==='완료')}),left=r.filter(gone).length,pool=rest.length?rest:r;
  var okRest=rest.filter(function(x){return x.se==='정상'}),under=r.some(function(x){return x.se==='정상'&&x.st==='운항중'&&!(old&&x.t<now)});
  var bad=pool.filter(function(x){return x.se!=='정상'}),wxn=bad.filter(wx).length,why=[];
  r.forEach(function(x){if(x.why&&why.indexOf(x.why)<0)why.push(x.why)});
  var o={r:r,n:n,rest:rest,okRest:okRest.length,left:left,under:under,why:why,cls:'',kind:'none',st:'편성 없음',txt:'오늘 운항 스케줄에 없습니다',gone:gone,
    guess:r.some(function(x){return gone(x)&&x.st==='출항전'}),next:okRest.filter(function(x){return x.t>=now})[0]||okRest[0]||null};
  if(!n)return o;
  var word=wxn===bad.length?'결항':wxn?'결항·휴항':'휴항';
  function cnt(k){return (pool.length===n?n+'편 '+(n>1?'모두 ':''):'남은 '+pool.length+'편 '+(pool.length>1?'모두 ':''))+k}
  if(!rest.length&&left){o.kind='done';o.st=o.guess?'시각 지남':under?'운항 중':'운항 마침';if(under&&!o.guess)o.cls='ok';
    o.txt=o.guess?left+'편의 출발 시각이 모두 지났습니다':under?'마지막 배가 운항 중이고 남은 배편은 없습니다':left===n?n+'편 모두 운항을 마쳤습니다':left+'편 운항을 마쳤고 '+(n-left)+'편은 뜨지 않았습니다'}
  else if(!okRest.length){o.kind='shut';o.word=word;o.wx=wxn>0;o.cls=wxn?'bad':'';o.st=wxn?'결항':'휴항';o.txt=cnt(word)}
  else if(!bad.length){o.kind='sail';o.cls='ok';o.st='운항';o.txt=cnt('정상 운항')}
  else{o.kind='part';o.cls='warn';o.st='일부 운항';o.txt=(rest.length===n?'':'남은 ')+rest.length+'편 중 '+okRest.length+'편 운항, '+bad.length+'편 '+word}
  return o}
// 추자를 거치기만 하는 편(진도~제주)인가. 스케줄에는 양 끝 항구만 나온다.
function via(s,x){return /추자/.test(s.route)&&!/추자/.test(x.frm+x.to)}
function others(s){return D.ships.filter(function(x){return x!==s&&shipState(x).okRest>0})}

/* ───── 배 한 척의 판정. 순서: 오늘 결항·휴항 → 오늘 운항 → 운항 마침 → 편성 없음 → 관측값 없음 → 지난 자료 → 확률 ───── */
function verdict(s){
  var L=D.live,B=L.buoy,stale=isStale(),old=isOld(),a=shipState(s),o={pct:null,cls:'',kind:stale?'stale':a.kind,a:a};
  var w=B?B.wh:null,ws=B?Math.round(B.ws*2)/2:null,nb=B?near(s.pts,w,ws):[],n=nb.length,c=nb.filter(function(p){return p[2]}).length,p=n?Math.round(c/n*100):null;
  var basis=n?'파고와 풍속이 '+(seaOld()?'그때와':'지금과')+' 비슷했던 과거 <b>'+n+'일</b> 가운데 <b>'+c+'일</b>에 '+esc(iga(s.name))+' 결항했습니다.':'';
  var at=' 운항 스케줄 '+ftime()+' 기준입니다.',has=L.schedule&&L.schedule.length,ask=old?ageTxt()+'에 받은 자료이니 터미널로 가기 전에 새로 받거나 선사에 확인하세요.':'';
  o.n=n;o.c=c;o.w=w;o.ws=ws;o.p=p;
  // 확률에 붙이는 말: 15% 미만 / 15~40 / 40~70 / 70 이상
  function word(p){return p<15?'운항 가능성이 높습니다':p<40?'결항할 수도 있습니다':p<70?'결항에 대비하세요':'결항 가능성이 높습니다'}
  function tip(p){return p<15?'예정대로 움직이셔도 좋습니다. 출발 전에 선사 공지만 한 번 확인하세요.'
    :p<40?'대체로 다니지만 결항한 날도 있었습니다. 출발 전에 선사 공지를 한 번 더 확인하세요.'
    :p<70?'비슷한 날 '+p+'%에 결항했습니다. 돌아가는 배는 하루 여유를 두고, 숙소에 연박이 되는지 미리 물어 두세요.'
    :'배가 뜨지 않을 가능성이 큽니다. 일정을 미루거나 다음 날 첫 배를 알아보세요.'}
  if(o.kind==='stale'){
    o.cls='none';o.label='오늘 운항 여부를 아직 모릅니다';
    o.basis='오늘 자료를 받지 못했습니다.'+(a.kind==='shut'?' '+dlabel()+'에는 '+a.txt+'이었습니다.':p!==null?' '+dlabel()+' '+ftime()+'에 받은 바다 값으로는 결항 확률이 <b>'+p+'%</b>였습니다. 지난 값이니 참고로만 보세요.':'');
    o.advice='"새로 받기"를 눌러 보거나 아래 선사에 확인하세요.';
  }else if(o.kind==='shut'){
    var ot=others(s);
    o.cls=a.wx?'bad':'none';o.label=(a.left?'남은 배편 ':'오늘 ')+a.word;
    o.basis='오늘 '+a.txt+'입니다'+(a.why.length?' (사유: '+esc(a.why.join(', '))+')':'')+'.'+at;
    o.advice=(a.left?'오늘은 이 배를 더 탈 수 없습니다. ':'오늘은 이 배를 탈 수 없습니다. ')+(ot.length?'오늘은 '+iga(ot[0].name)+' 다닙니다. ':'')+'다음 운항은 아래 선사에 확인하고, 숙소 연박이나 다른 배편을 준비하세요.';
  }else if(o.kind==='sail'||o.kind==='part'){
    o.label=o.kind==='sail'?'오늘 운항합니다':'오늘 '+a.okRest+'편만 운항합니다';o.pct=p;
    o.basis='오늘 '+a.txt+(o.kind==='sail'?'으로 올라 있습니다.':'입니다.')+at+(basis?' '+basis:'');
    if(o.kind==='part'||(p!==null&&p>=40))o.cls='warn';
    o.advice=old?ask.trim():p===null?'바다 관측값을 받지 못해 결항 가능성은 알 수 없습니다. 출발 전에 선사에 확인하세요.':p<15?'예정대로 움직이셔도 좋습니다. 출발 전에 선사 공지만 한 번 확인하세요.'
      :p<40?'지금은 운항합니다. 바다가 나빠질 수 있으니 출발 전에 선사 공지를 한 번 더 확인하세요.'
      :p<70?(seaOld()?'지금은 운항으로 올라 있지만 관측 때 바다가 거칠었습니다.':'지금은 운항하지만 바다가 거칩니다.')+' 비슷한 날 결항한 적이 많으니 터미널로 가기 전에 선사에 꼭 다시 확인하세요.'
      :'지금은 운항으로 올라 있지만 비슷한 날 대부분 결항했습니다. 터미널로 가기 전에 선사에 꼭 확인하고, 배가 못 뜰 때 묵을 곳과 일정을 미리 정해 두세요.';
  }else if(o.kind==='done'){
    o.cls='none';o.label=a.guess?'오늘 배편 시각이 지났습니다':a.under?'남은 배편이 없습니다':'오늘 운항을 마쳤습니다';
    o.basis=a.guess?ftime()+'에 받은 자료에서 '+a.txt+'. 실제로 떠났는지는 이 자료로 알 수 없습니다.':'오늘 '+a.txt+'.'+at;
    o.advice=a.guess?'"새로 받기"를 눌러 보거나 아래 선사에 확인하세요.':'오늘 남은 배편은 없습니다. 아래 예보는 내일부터 참고하세요.';
  }else if(o.kind==='none'&&has){
    o.cls='none';o.label='오늘은 배편이 없습니다';
    o.basis='오늘 운항 스케줄에 '+esc(s.name)+' 배편이 올라 있지 않습니다.'+at;
    var ot2=others(s);o.advice=(ot2.length?'오늘은 '+iga(ot2[0].name)+' 다닙니다. ':'')+'다음 운항일은 아래 선사에 확인하세요.';
  }else if(!B){
    o.cls='none';o.label='지금은 확률을 낼 수 없습니다';
    o.basis='운항 스케줄과 추자도 해양기상부이의 파고·풍속 값을 받지 못했습니다.';
    o.advice='운항 여부는 아래 선사에 확인하세요. 관측값이 들어오면 확률을 다시 보여 드립니다.';
  }else{
    o.pct=p;o.cls=p<15?'':'warn';o.label=word(p);o.advice=old?ask.trim():tip(p);
    o.basis='오늘 운항 스케줄을 받지 못해 바다 상태로만 본 값입니다. '+basis;
  }
  return o}

/* ───── 홈: 뱃길 화면과 같은 판정(verdict)으로 답을 쓴다 ───── */
var lastFail=false;
function renderHome(){
  var L=D.live,B=L.buoy,stale=isStale(),old=isOld(),has=L.schedule&&L.schedule.length,V=D.ships.map(verdict);
  var A=$('homeAnswer'),cls='',ans,kd=kday(),hr=+know().slice(0,2);
  $('homeDay').textContent=(+kd.slice(4,6))+'월 '+(+kd.slice(6))+'일 · 추자도 신양2리';
  var sail=[],shut=[],done=[];
  V.forEach(function(v,i){var k=v.a.kind;(k==='sail'||k==='part'?sail:k==='shut'?shut:k==='done'?done:[]).push(D.ships[i])});
  if(stale){ans=hr<6?'오늘 운항 자료는 오전 6시부터 들어옵니다':'오늘 운항 자료를 아직 받지 못했습니다';cls='dim'}
  else if(!has){ans='운항 스케줄을 받지 못했습니다';cls='dim'}
  else if(sail.length){
    var full=V.every(function(v){return v.a.kind==='sail'&&v.a.rest.length===v.a.n});
    ans=sail.length===D.ships.length?(full?'오늘 배가 다닙니다':V.every(function(v){return v.a.kind==='sail'})?'오늘 남은 배편이 다닙니다':'오늘 일부 배편만 다닙니다')
      :sail.length===1?(done.length&&!shut.length?sail[0].name+' 배편이 남아 있습니다':'오늘은 '+sail[0].name+'만 다닙니다'):'오늘 일부 배편만 다닙니다'}
  else if(done.length&&V.some(function(v){return v.a.kind==='done'&&v.a.guess})){ans='오늘 배편 시각이 모두 지났습니다';cls='dim'}
  else if(done.length&&!shut.length&&!V.some(function(v){return v.a.under})){ans='오늘 배편은 모두 끝났습니다';cls='dim'}
  else if(done.length||V.some(function(v){return v.a.left})){ans='오늘 남은 배편이 없습니다';cls='dim'}
  else{ans='오늘은 배가 다니지 않습니다';cls='bad'}
  A.className='answer'+(cls?' '+cls:'');A.textContent=ans;
  // 다음 배
  var nx=null,ns=null;if(!stale)V.forEach(function(v,i){var x=v.a.next;if(x&&(!nx||x.t<nx.t)){nx=x;ns=D.ships[i]}});
  var hn=$('homeNext');hn.hidden=!nx;if(nx)hn.textContent='다음 배는 '+hm(nx.t)+'에 '+nx.frm+'에서 '+ro(nx.to)+' 떠납니다. '+nx.ship+'입니다.'+(via(ns,nx)?' 상추자도를 거치며, 추자에 닿는 시각은 선사에 확인하세요.':'');
  // 거친 날: 운항으로 올라 있어도 비슷한 날 결항이 잦았으면 먼저 알린다
  var rough=stale?[]:V.filter(function(v){return (v.a.kind==='sail'||v.a.kind==='part')&&v.p!==null&&v.p>=40});
  var hr2=$('homeRisk'),adv=stale?'':advis().join(', '),top=rough.length?rough.reduce(function(a,b){return b.p>a.p?b:a}):null,oldPre='';
  var so=seaOld(),rs=top?'파고와 바람이 '+(so?'그때와':'지금과')+' 비슷했던 날 가운데 '+top.p+'%에 '+iga(D.ships[V.indexOf(top)].name)+' 결항했습니다. ':'';
  hr2.hidden=old||(!top&&!adv);
  // 자료가 오래됐으면 경고를 따로 두지 않고 아래 '받은 자료' 상자 한 곳에 모은다
  if(old)oldPre=(top?ftime()+'에는 바다가 거칠었습니다. '+rs:'')+(adv?'그때 제주도앞바다에 '+adv+'가 내려져 있었습니다. ':'');
  else if(top||adv)hr2.innerHTML=(adv?'<b>제주도앞바다에 '+esc(adv)+'가 내려져 있습니다.</b> ':so&&B?'<b>'+esc(B.time.slice(11))+' 관측 때 바다가 거칠었습니다.</b> ':'<b>바다가 거칩니다.</b> ')+esc(rs)+'터미널로 가기 전에 선사에 다시 확인하세요.';
  $('homeStale').hidden=!stale&&!old&&has;
  $('homeStaleT').textContent=stale?(hr<6?'지금은 ':'')+dlabel()+' '+ftime()+'에 받은 자료'+(hr<6?'를 보여 드립니다.':'입니다.')+' 오늘 운항 여부는 선사에 확인하세요.'
    :old?oldPre+(ftime()>='20:00'?ftime()+'에 받은 오늘의 마지막 자료입니다. 자료는 오후 8시까지 바뀝니다.':ftime()+'에 받은 자료입니다('+ageTxt()+'). 그 뒤에 바뀌었을 수 있으니 새로 받거나 선사에 확인하세요.'):'운항 여부는 선사에 확인하세요.';
  $('homeRef').hidden=!$('homeStale').hidden;
  $('homeCall').hidden=!$('homeStale').hidden||!shut.length;
  $('homeShips').innerHTML=has?D.ships.map(function(s,i){var v=V[i],a=v.a,ex='';
    if(!stale&&(a.kind==='sail'||a.kind==='part')&&v.p!==null)ex=' · '+(old?ftime()+' 기준 ':'비슷한 날 ')+'결항 확률 '+v.p+'%';
    return '<li><a class="rowlink" href="#ferry" data-ship="'+i+'"><span class="grow"><b>'+esc(s.name)+'</b><small>'+(stale?dlabel()+' ':'')+esc(a.txt)+(a.why.length?' · '+esc(a.why.join(', ')):'')+ex+'</small></span>'+(stale?'':'<span class="pill '+a.cls+'">'+a.st+'</span>')+'<i class="chev"></i></a></li>'}).join(''):'';
  $('homeMeta').textContent=(stale?dlabel()+' ':'')+ftime()+'에 받은 자료'+(lastFail?' · 방금은 새로 받지 못했습니다':'');
  $('seaHead').textContent=stale?dlabel()+' 추자 바다':so?'추자 바다':'지금 추자 바다';
  $('seaNums').innerHTML=B?'<div><b>'+f1(B.wh)+'<i>m</i></b><span>파고</span></div><div><b>'+f1(B.ws)+'<i>m/s</i></b><span>바람</span></div><div><b>'+esc(B.time.slice(11))+'</b><span>'+(stale?dlabel()+' 관측':'관측 시각')+'</span></div>':'';
  $('seaLine').textContent=!B?'추자도 바다 관측값을 받지 못했습니다.':so?'마지막으로 받은 관측값입니다. 지금 바다와 다를 수 있습니다.':top&&B.wh<2?'파도는 '+f1(B.wh)+' m로 높지 않지만 바람이 '+f1(B.ws)+' m/s로 붑니다. 이런 날에 결항이 잦았습니다.':B.wh<1?'파도가 낮습니다(1 m 미만).':B.wh<2?'파도가 조금 있습니다(1~2 m).':'파도가 높습니다(2 m 이상). 바닷가 가까이는 조심하세요.';
  $('seaNote').textContent=!B?'관측값을 받지 못해 보통 때의 바다 소리를 들려 드립니다. 만든 소리이며, 현장 녹음은 준비하고 있습니다.':(so?'마지막으로 받은':'지금의')+' 파고와 바람 값으로 만든 소리입니다. 현장 녹음은 준비하고 있습니다.';
  $('wave').style.display=B?'':'none';
  // 물결 한 줄: 파고가 높을수록 크게, 바람이 셀수록 촘촘하고 빠르게
  var wh=B?Math.max(0,B.wh):0.5,ws=B?Math.max(0,B.ws):3,amp=Math.max(2.5,Math.min(18,wh*7)),len=Math.max(80,200-ws*8),d='M0 22';
  len=800/Math.round(800/len);
  for(var x=0;x<=1600;x+=6)d+=' L'+x+' '+(22+amp*Math.sin(x/len*6.2832)).toFixed(1);
  $('wave').innerHTML='<g><path d="'+d+'"/></g>';$('wave').style.setProperty('--dur',Math.max(5,14-ws*.5)+'s');
  var dw=P['대왕산'],n=M.pois.filter(function(p){return p.v}).length;
  if(!$('homeShot').firstChild)$('homeShot').innerHTML=(dw&&dw.ph?'<img src="'+dw.ph[1].s+'" alt="'+esc(dw.ph[1].a)+'" decoding="async">':'')+'<span>소리 지도 열기<small>대왕산, 장작평사를 비롯한 신양2리 명소 '+n+'곳</small></span>';
}
$('homeShips').addEventListener('click',function(e){var a=e.target.closest('[data-ship]');if(a){ship=+a.dataset.ship;store('sinyang.ship',String(ship))}});

/* ───── 바다 소리: 현재 파고·바람 값으로 만든다(녹음 아님) ───── */
var ac=null,gain=null,lp=null,lg=null,sounding=false;
var LB=[$('listen'),$('listen2')];
function listenLabel(t){chip();LB.forEach(function(b){b.textContent=t||(sounding?'바다 소리 끄기':'바다 소리 듣기');b.setAttribute('aria-pressed',String(sounding))})}
function tuneSound(){if(!ac)return;var B=D.live.buoy,wh=B?Math.max(.2,B.wh):.6,ws=B?Math.max(0,B.ws):3;
  lp.frequency.value=600+Math.min(1400,ws*90);lg.gain.value=Math.min(.34,.1+wh*.09)}
function listen(){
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
  }catch(e){sounding=false;listenLabel('이 기기에서는 소리를 낼 수 없습니다')}
}
LB.forEach(function(b){b.onclick=listen});
$('sndChip').onclick=function(){if(sounding)listen();var t=cur&&$('v-'+cur).querySelector('h1');if(t)t.focus({preventScroll:true})};
// 끄는 단추가 화면에 안 보이면 어느 화면에서든 떠 있는 끄기 단추를 낸다
function seen(b){var r=b.getBoundingClientRect(),tb=document.querySelector('.tabs');return r.width>0&&r.bottom>0&&r.top<window.innerHeight-(tb?tb.offsetHeight:0)}
var chipT=0;addEventListener('scroll',function(){if(sounding&&!chipT)chipT=setTimeout(function(){chipT=0;chip()},120)},{passive:true});
function chip(){var lb=cur==='home'?LB[0]:cur==='map'?LB[1]:null,on=sounding&&!(lb&&seen(lb));$('sndChip').hidden=!on;document.body.classList.toggle('snd-on',on)}
document.addEventListener('visibilitychange',function(){if(document.hidden&&sounding)listen()});

/* ───── 뱃길 ───── */
var ship=Math.min(D.ships.length-1,Math.max(0,+store('sinyang.ship')||0)),DIR={N:'북',NE:'북동',E:'동',SE:'남동',S:'남',SW:'남서',W:'서',NW:'북서',NNE:'북북동',ENE:'동북동',ESE:'동남동',SSE:'남남동',SSW:'남남서',WSW:'서남서',WNW:'서북서',NNW:'북북서'};
D.ships.forEach(function(s,i){var b=document.createElement('button');b.textContent=s.name;b.onclick=function(){ship=i;store('sinyang.ship',String(i));renderFerry()};$('ships').appendChild(b)});
$('ships').style.setProperty('--n',D.ships.length);
function pill(s,a){var off=s.se!=='정상',late=!off&&s.st==='출항전'&&a.gone(s);
  if(isStale())return off?'<span class="pill">'+(wx(s)?'결항':'휴항')+'</span>':'';
  var was=!off&&s.st==='운항중'&&isOld()&&a.gone(s);
  if(was)return '<span class="pill">'+ftime()+' 기준 운항 중</span>';
  var c=off?(wx(s)?'bad':''):late?'':s.st==='운항중'?'ok':s.st==='출항전'?'go':'';
  var t=off?(wx(s)?'결항':'휴항'):late?'시각 지남':s.st==='출항전'?'출항 전':s.st==='운항중'?'운항 중':s.st==='완료'?'운항 마침':s.st;
  return '<span class="pill '+c+'">'+esc(t)+'</span>'}
var fcOpen=false;
function renderFerry(){
  var L=D.live,s=D.ships[ship],stale=isStale(),old=isOld(),v=verdict(s),has=L.schedule&&L.schedule.length;
  $('fetched').textContent=(+L.fetched.slice(5,7))+'월 '+(+L.fetched.slice(8,10))+'일 '+ftime()+'에 받은 자료'+(lastFail?' · 방금은 새로 받지 못했습니다':'');
  $('ferryStale').hidden=!stale&&!old;
  $('ferryStaleT').textContent=stale?'오늘 자료가 아닙니다. '+dlabel()+' '+ftime()+'에 받은 자료이며, 지금 바다와 다를 수 있습니다.':ftime()>='20:00'?ftime()+'에 받은 오늘의 마지막 자료입니다. 자료는 오후 8시까지 바뀝니다.':ftime()+'에 받은 자료입니다('+ageTxt()+'). 그 뒤에 바뀌었을 수 있습니다.';
  [].forEach.call($('ships').children,function(b,i){b.setAttribute('aria-pressed',String(i===ship))});
  $('verdict').className='verdict '+v.cls;
  $('vRoute').textContent=s.route.replace(/\s*↔\s*/g,'-')+' · '+s.kind;
  $('vLabel').textContent=v.label;
  var m=$('vMeter');m.hidden=v.pct===null||v.cls==='none';m.firstElementChild.textContent=!stale&&!old&&seaOld()&&L.buoy?L.buoy.time.slice(11)+' 관측 기준 결항 확률':'비슷한 날 결항 확률';
  if(v.pct!==null){m.style.color='var(--'+(v.pct<15?'blue':'amber')+')';m.querySelector('i').style.setProperty('--p',v.pct+'%');$('vPct').textContent=v.pct+'%'}
  var nx=stale?null:v.a.next,vn=$('vNext');vn.hidden=!nx;if(nx)vn.innerHTML='다음 배 '+hm(nx.t)+' · '+esc(nx.frm)+ARW+esc(nx.to);
  $('vBasis').innerHTML=v.basis;var av=stale?[]:advis();$('vAdvice').textContent=(av.length&&(v.a.kind==='sail'||v.a.kind==='part')?(old?ftime()+' 기준으로 ':'')+'제주도앞바다에 '+av.join(', ')+'가 내려져 있습니다. ':'')+v.advice;
  // 선사 연락처
  var op=OP[s.name];$('opSec').hidden=!op;
  if(op){$('opHead').textContent=s.name+' 선사에 확인하기';
    $('op').innerHTML='<p class="lead"><b>'+esc(op.n)+'</b> '+esc(op.tel)+(op.hrs?' ('+esc(op.hrs)+')':'')+'</p><div class="btns"><a class="btn line" href="tel:'+op.tel.replace(/\D/g,'')+'">전화 걸기</a><a class="btn line" href="'+esc(op.url)+'" target="_blank" rel="noopener">선사 홈페이지 열기</a></div>'}
  // 오늘 편성
  var mine=v.a.r;
  $('schedHead').textContent=dlabel()+' '+s.name+' 배편';
  $('viaNote').hidden=!mine.some(function(x){return via(s,x)});
  $('sched').innerHTML=mine.length?mine.map(function(x){var nt=via(s,x)?'상추자도 경유':/추자/.test(x.frm)?'추자에서 나가는 배':/추자/.test(x.to)?'추자로 들어오는 배':'';
    return '<li><time>'+hm(x.t)+'</time><div class="grow"><span>'+esc(x.frm)+ARW+esc(x.to)+'</span>'+(nt||x.why?'<small>'+esc([nt,x.why].filter(Boolean).join(' · '))+'</small>':'')+'</div>'+pill(x,v.a)+'</li>'}).join('')
    :'<li><div class="grow"><small>'+(has?'이날 운항 스케줄에 이 배가 없습니다.':'운항 스케줄을 받지 못했습니다. 아래 선사에 확인하세요.')+'</small></div></li>';
  // 예보로 본 확률. 지난 때는 빼고, 오늘 결과가 정해졌으면 오늘 줄을, 관측값으로 낸 확률이 위에 있으면 지금 때의 줄을 뺀다.
  var kd=kday(),pmNow=+know().slice(0,2)>=12,skipToday=v.kind==='shut'||v.kind==='done'||(v.kind==='none'&&has);
  var Ft=(L.fc||[]).filter(function(f){var d=f.ef.slice(0,8);return d>kd||(d===kd&&(f.ef.slice(8,10)==='12'||!pmNow))});
  var F=Ft.filter(function(f){var d=f.ef.slice(0,8),pm=f.ef.slice(8,10)==='12';return !(d===kd&&(skipToday||(v.pct!==null&&pm===pmNow)))});$('fcSec').hidden=!F.length;
  if(F.length){var WD=['일','월','화','수','목','금','토'];
    $('fcHead').textContent=(skipToday?'내일부터의 예보로 본 ':'앞으로의 예보로 본 ')+s.name+' 결항 확률';
    $('fc').innerHTML=F.map(function(f,i){var y=+f.ef.slice(0,4),mo=+f.ef.slice(4,6),da=+f.ef.slice(6,8),pm=f.ef.slice(8,10)==='12';
      var p=prob(s.pts,(f.wh1+f.wh2)/2,(f.s1+f.s2)/2),hi=prob(s.pts,f.wh2,f.s2);
      return '<li'+(i>3&&!fcOpen?' hidden':'')+'><span class="d">'+mo+'/'+da+' '+WD[new Date(y,mo-1,da).getDay()]+'<small>'+(pm?'오후':'오전')+'</small></span><div class="grow"><span class="num">파고 '+f.wh1.toFixed(1)+'~'+f.wh2.toFixed(1)+' m</span><small class="num">바람 '+f.s1+'~'+f.s2+' m/s · '+esc(f.wf||'')+(hi>p+9?' · 예보의 높은 쪽이면 '+hi+'%':'')+'</small></div><span class="p '+tone(p)+'">'+p+'%</span></li>'}).join('');
    var fm=$('fcMore');fm.hidden=F.length<=4;fm.textContent=fcOpen?'예보 접기':'예보 '+(F.length-4)+'줄 더 보기';fm.setAttribute('aria-expanded',String(fcOpen));
    var t0=L.fc[0].fc;$('fcNote').textContent='기상청 제주도북부앞바다 해상예보('+(+t0.slice(4,6))+'월 '+(+t0.slice(6,8))+'일 '+t0.slice(8,10)+'시 발표)의 파고·풍속 범위 가운데 값으로 계산했습니다. 파고와 바람이 예보 범위의 높은 쪽이면 확률이 더 높아집니다.'+(v.pct!==null?' 구역 전체 예보라 추자도 관측값으로 낸 위의 확률과 다를 수 있습니다.':' 구역 전체 예보라 추자도 바다와 다를 수 있습니다.')}
  // 바다
  var jw=advis();
  $('warnLine').textContent=(stale||old?ftime()+' 기준으로 ':'')+(jw.length?'제주도앞바다에 '+jw.join(', ')+'가 내려져 있습니다.':'제주도앞바다에 해상 특보가 없습니다.');
  $('warnLine').style.color=jw.length?'var(--red)':'';
  var h='',f0=stale?null:Ft[0],B=L.buoy;
  $('seaHead2').textContent=stale?dlabel()+' 바다':seaOld()?'바다':'지금 바다';
  if(B)h+='<dt>바다 관측(부이)</dt><dd class="num">파고 '+f1(B.wh)+' m · 바람 '+f1(B.ws)+' m/s (순간 '+f1(B.gst)+') · '+esc(B.time.slice(11))+' 관측</dd>';
  if(f0){var d1=DIR[f0.w1]||f0.w1,d2=DIR[f0.w2]||f0.w2;h+='<dt>예보</dt><dd class="num">파고 '+f0.wh1.toFixed(1)+'~'+f0.wh2.toFixed(1)+' m · '+esc(d1)+'풍'+(d2&&d2!==d1?'에서 '+esc(d2)+'풍':'')+' '+f0.s1+'~'+f0.s2+' m/s · '+esc(f0.wf||'')+'</dd>'}
  $('seaKv').innerHTML=h||'<dt>관측</dt><dd>추자도 부이 값을 받지 못했습니다.</dd>';
  $('windKv').innerHTML=L.stations.map(function(x){return '<dt>'+esc(x.name)+'</dt><dd class="num">바람 '+x.wind.toFixed(1)+' · 순간 최대 '+x.gust10.toFixed(1)+' m/s</dd>'}).join('');
  $('seaNote2').textContent=L.stations[0].time.slice(11)+' 무렵 한국해양교통안전공단 관측값입니다.';
  if($('proof').open)renderProof();
}
$('fcMore').onclick=function(){fcOpen=!fcOpen;renderFerry()};
function cssv(n){return getComputedStyle(document.documentElement).getPropertyValue(n).trim()}
// 하루씩 빼놓고 맞춰 본 결과. 한 번만 셈하고, 화면이 한가할 때 미리 해 둔다
function calcAcc(s){
  if(!s.acc){var Pt=s.pts,Rr=Pt.map(function(p,i){var o=Pt.slice(0,i).concat(Pt.slice(i+1)),nb=near(o,p[0],p[1]);return [nb.filter(function(q){return q[2]}).length/nb.length,p[2]]});
    s.acc={n:Rr.length,ok:Rr.filter(function(r){return (r[0]>=.5)===!!r[1]}).length,miss:Rr.filter(function(r){return r[1]&&r[0]<.15}).length,
      bins:[[0,.05],[.05,.15],[.15,.4],[.4,.7],[.7,1.01]].map(function(b){var x=Rr.filter(function(r){return r[0]>=b[0]&&r[0]<b[1]});return [b,x.length,x.filter(function(r){return r[1]}).length]})}}
}
function renderProof(){
  var s=D.ships[ship],B=D.live.buoy,w=B?B.wh:null,ws=B?Math.round(B.ws*2)/2:null;
  $('howText').textContent='추자도 부이의 파고와 풍속이 지금과 비슷했던 과거 날짜를 모으고, 그 가운데 '+iga(s.name)+' 결항한 날의 비율을 확률로 씁니다. 비슷한 날이 25일보다 적으면 가장 가까운 25일을 씁니다.';
  $('scHead').textContent=s.name+' 운항일 '+s.pts.length.toLocaleString()+'일의 파고·풍속';
  var c=$('scatter'),g=c.getContext('2d'),fs=rfs(),W=c.clientWidth||350,H=Math.round(W*.72+40*fs),Lf=20+26*fs,R=12,T=10,B2=18+26*fs;
  c.width=W*2;c.height=H*2;g.setTransform(2,0,0,2,0,0);
  var X=function(v){return Lf+(v/5)*(W-Lf-R)},Y=function(v){return H-B2-(v/20)*(H-T-B2)};
  g.clearRect(0,0,W,H);g.font='400 '+(15*fs)+'px '+cssv('--font');g.lineWidth=.5;g.strokeStyle=cssv('--line');g.fillStyle=cssv('--muted');
  for(var i=0;i<=5;i++){g.beginPath();g.moveTo(X(i),T);g.lineTo(X(i),H-B2);g.stroke();g.textAlign='center';g.fillText(i,X(i),H-B2+17*fs)}
  for(var j=0;j<=20;j+=5){g.beginPath();g.moveTo(Lf,Y(j));g.lineTo(W-R,Y(j));g.stroke();g.textAlign='right';g.fillText(j,Lf-5,Y(j)+5*fs)}
  g.textAlign='center';g.fillText('파고 (m)',(Lf+W-R)/2,H-5);
  g.save();g.translate(14*fs,(T+H-B2)/2);g.rotate(-Math.PI/2);g.fillText('풍속 (m/s)',0,0);g.restore();
  // 정상 운항한 날은 파란 점, 결항한 날은 빨간 가위표: 색을 못 가려도 모양으로 구분된다
  g.fillStyle=cssv('--shore');s.pts.forEach(function(p){if(!p[2]){g.beginPath();g.arc(X(Math.min(5,p[0])),Y(Math.min(20,p[1])),2,0,7);g.fill()}});
  g.strokeStyle=cssv('--red');g.lineWidth=1.6;g.lineCap='round';s.pts.forEach(function(p){if(p[2]){var cx=X(Math.min(5,p[0])),cy=Y(Math.min(20,p[1])),q=3.4;g.beginPath();g.moveTo(cx-q,cy-q);g.lineTo(cx+q,cy+q);g.moveTo(cx+q,cy-q);g.lineTo(cx-q,cy+q);g.stroke()}});
  var cz=s.pts.filter(function(p){return p[2]}),avg=function(a,i){return a.length?a.reduce(function(t,p){return t+p[i]},0)/a.length:0},nz=s.pts.filter(function(p){return !p[2]});
  $('scatter').setAttribute('aria-label','과거 '+s.pts.length+'일의 파고와 풍속 그림. 결항한 '+cz.length+'일은 평균 파고 '+avg(cz,0).toFixed(1)+' m, 풍속 '+avg(cz,1).toFixed(1)+' m/s였고, 정상 운항한 '+nz.length+'일은 평균 파고 '+avg(nz,0).toFixed(1)+' m, 풍속 '+avg(nz,1).toFixed(1)+' m/s였습니다.');
  $('scatSum').textContent='결항한 '+cz.length+'일(가위표)은 평균 파고 '+avg(cz,0).toFixed(1)+' m·풍속 '+avg(cz,1).toFixed(1)+' m/s, 정상 운항한 '+nz.length+'일(점)은 평균 파고 '+avg(nz,0).toFixed(1)+' m·풍속 '+avg(nz,1).toFixed(1)+' m/s였습니다.';
  if(w!==null){g.strokeStyle=cssv('--ink');g.lineWidth=1.5;g.beginPath();g.ellipse(X(w),Y(ws),(RW/5)*(W-Lf-R),(RS/20)*(H-T-B2),0,0,7);g.stroke();g.fillStyle=cssv('--ink');g.beginPath();g.arc(X(w),Y(ws),2.8,0,7);g.fill()}
  // 하루씩 빼놓고 나머지로 확률을 낸 뒤 실제 결과와 맞춰 본다
  calcAcc(s);
  $('acc').innerHTML='<tr><th>앱이 낸 확률</th><th>날짜 수</th><th>결항한 날</th><th>실제 비율</th></tr>'+s.acc.bins.map(function(b){return b[1]?'<tr><td>'+Math.round(b[0][0]*100)+'~'+Math.min(100,Math.round(b[0][1]*100))+'%</td><td>'+b[1]+'일</td><td>'+b[2]+'일</td><td><b>'+(b[2]/b[1]*100).toFixed(1)+'%</b></td></tr>':''}).join('');
  $('accNote').textContent='과거 '+s.acc.n+'일을 하루씩 빼놓고 나머지 날짜만으로 확률을 낸 뒤, 그날 실제 결과와 견주었습니다. 50%를 기준으로 가르면 '+(s.acc.ok/s.acc.n*100).toFixed(1)+'%의 날이 맞았습니다. 15% 미만으로 봤는데 결항한 날도 '+s.acc.miss+'일 있었습니다. 안개나 오후에 갑자기 나빠진 날처럼 파고·풍속만으로는 알 수 없는 경우입니다.';
  var rates=s.dayrate.map(function(a){return a[0]?a[1]/a[0]*100:0}),mx=Math.max(40,Math.max.apply(null,rates)),mo=+kday().slice(4,6)-1;
  $('months').innerHTML=rates.map(function(r,i){return '<div role="listitem" aria-label="'+(i+1)+'월 '+Math.round(r)+'%'+(i===mo?', 이번 달':'')+'"'+(i===mo?' class="now"':'')+'><em aria-hidden="true">'+Math.round(r)+'</em><i style="height:'+(r/mx*70)+'%"></i><span aria-hidden="true">'+(i+1)+'</span></div>'}).join('');
  $('facts').textContent=ym(s.first)+'부터 '+ym(s.last)+'까지 '+eun(s.name)+' '+s.sail.toLocaleString()+'편이 편성됐고, 그중 '+s.ctrl.toLocaleString()+'편('+(s.ctrl/s.sail*100).toFixed(1)+'%)이 날씨 때문에 결항했습니다.';
}
$('proof').addEventListener('toggle',function(){if(this.open)renderProof()});

/* ───── 지도 ───── */
var CN={'항구':'항구','전망':'전망·등대','산':'산','해변':'해변','유적':'유적'};
var Z={sy:[528,508,236,212],all:[0,0,M.w,M.h],ha:[430,200,570,520],sang:[70,40,300,270]},zoom='sy',vb=Z.sy.slice(),sel=Math.max(0,M.pois.findIndex(function(p){return p.n==='대왕산'})),anim=null;
(function(){var v=store('sinyang.sel');if(v!==null&&v!==true&&M.pois[+v])sel=+v})();
function ll(p){return [GEO.LAT1-p.y/GEO.K,GEO.LON0+p.x/(GEO.C*GEO.K)]}
function xy(lat,lon){return [(lon-GEO.LON0)*GEO.C*GEO.K,(GEO.LAT1-lat)*GEO.K]}
function desc(p){return p.isl+'도 · '+CN[p.c]+(p.ele?' · 해발 '+Math.round(+p.ele)+' m':'')+(p.approx?' · 위치 추정':'')}
function unit(){var b=$('mapBox'),W=b.clientWidth||350,H=b.clientHeight||315;return Math.max(vb[2]/W,vb[3]/H)}
// 겹친 표시점을 화면에서만 살짝 벌린다(자료의 위치는 그대로). 고른 곳은 제자리에 둔다.
function spread(k,R,far){var n=M.pois.length,X=[],Y=[],i,j,it;
  for(i=0;i<n;i++){X.push(M.pois[i].x);Y.push(M.pois[i].y)}
  for(it=0;it<8;it++)for(i=0;i<n;i++)for(j=i+1;j<n;j++){
    var ri=far&&i!==sel?6.5:i===sel?R+3:R,rj=far&&j!==sel?6.5:j===sel?R+3:R,need=(ri+rj+1.5)*k,dx=X[j]-X[i],dy=Y[j]-Y[i],d=Math.hypot(dx,dy)||.01;
    if(d>=need)continue;var push=(need-d)/2,ux=dx/d,uy=dy/d,wi=i===sel?0:j===sel?2:1,wj=j===sel?0:i===sel?2:1;
    X[i]-=ux*push*wi;Y[i]-=uy*push*wi;X[j]+=ux*push*wj;Y[j]+=uy*push*wj}
  // 너무 멀리 밀리지는 않게(18px까지)
  for(i=0;i<n;i++){var ox=X[i]-M.pois[i].x,oy=Y[i]-M.pois[i].y,o=Math.hypot(ox,oy),mx=18*k;if(o>mx){X[i]=M.pois[i].x+ox/o*mx;Y[i]=M.pois[i].y+oy/o*mx}}
  return [X,Y]}
function marks(){
  var k=unit(),ppu=1/k,far=ppu<.4,R=Math.max(9,Math.min(13,9+(ppu-.35)/.25*4)),s='',fs=rfs(),sp=spread(k,R,far),PX=sp[0],PY=sp[1];
  function hit(x,y,w,h,pad){return M.pois.some(function(q,qi){return PX[qi]>x-pad&&PX[qi]<x+w+pad&&PY[qi]>y-pad&&PY[qi]<y+h+pad})}
  if(ppu>.5)M.vil.forEach(function(v){var w=v.n.length*14*fs*k,h=16*fs*k;if(hit(v.x-w/2,v.y+22*k-h,w,h,R*k))return;
    s+='<text x="'+v.x+'" y="'+(v.y+22*k)+'" text-anchor="middle" font-size="'+(14*fs*k)+'" fill="var(--ink-2)" font-weight="700" stroke="var(--land)" stroke-width="'+(3*k)+'" paint-order="stroke" stroke-linejoin="round">'+esc(v.n)+'</text>'});
  if(vb[2]>800)s+='<text x="250" y="335" text-anchor="middle" font-size="'+(16*fs*k)+'" font-weight="700" fill="var(--ink-2)">상추자도</text><text x="850" y="580" text-anchor="middle" font-size="'+(16*fs*k)+'" font-weight="700" fill="var(--ink-2)">하추자도</text>';
  var order=M.pois.map(function(_,i){return i}).filter(function(i){return i!==sel});order.push(sel);
  order.forEach(function(i){var p=M.pois[i],x=PX[i],y=PY[i],on=i===sel,dot=far&&!on,rr=dot?6.5:on?R+3:R,r=rr*k,fill=on?'var(--ink)':p.v?'var(--blue)':'var(--bg)',tx=on||p.v?'var(--on-blue)':'var(--blue)',snd=(P[p.n]||{}).snd;
    var seen=x>=vb[0]&&x<=vb[0]+vb[2]&&y>=vb[1]&&y<=vb[1]+vb[3];
    s+='<g class="mk" tabindex="'+(seen?0:-1)+'" role="button" aria-label="'+(i+1)+'번 '+esc(p.n)+(snd?', 소리 이야기 있음':'')+(on?', 고른 곳':'')+'" aria-pressed="'+on+'" data-i="'+i+'"><circle cx="'+x+'" cy="'+y+'" r="'+(22*k)+'" fill="transparent"/>'+
      (snd&&!dot?'<path d="'+arc(x,y,(rr+4)*k)+arc(x,y,(rr+8)*k)+'" fill="none" stroke="var(--blue)" stroke-width="'+(1.8*k)+'" stroke-linecap="round"/>':'')+
      '<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+fill+'" stroke="'+(on||p.v?'var(--bg)':'var(--blue)')+'" stroke-width="'+((on?2.5:1.8)*k)+'"'+(p.approx&&!dot?' stroke-dasharray="'+(3.5*k)+' '+(2.5*k)+'"':'')+'/>'+
      (dot?'':'<text x="'+x+'" y="'+(y+rr*.36*k)+'" text-anchor="middle" font-size="'+(rr*1.02*k)+'" font-weight="700" fill="'+tx+'" style="pointer-events:none">'+(i+1)+'</text>')+'</g>'});
  // 고른 곳의 이름표: 화면 안에 있을 때만, 둘레 열두 자리 가운데 다른 표시점을 가리지 않는 자리에 둔다. 그런 자리가 없으면 그리지 않는다(이름은 지도 바로 아래에 나온다)
  var p=M.pois[sel],sx=PX[sel],sy=PY[sel],lab='';
  if(sx>=vb[0]&&sx<=vb[0]+vb[2]&&sy>=vb[1]&&sy<=vb[1]+vb[3]){
    var lw=(p.n.length*15.5*fs+24)*k,lh=(14+16*fs)*k,gp=(R+3+7)*k,best=null,bs=1e9,m=(far?7:R)*k;
    var g2=gp+R*1.6*k,dg=gp*.75;
    [[sx-lw/2,sy-gp-lh],[sx-lw/2,sy+gp],[sx+gp,sy-lh/2],[sx-gp-lw,sy-lh/2],[sx+dg,sy-dg-lh],[sx-dg-lw,sy-dg-lh],[sx+dg,sy+dg],[sx-dg-lw,sy+dg],[sx-lw/2,sy-g2-lh],[sx-lw/2,sy+g2],[sx+g2,sy-lh/2],[sx-g2-lw,sy-lh/2]].forEach(function(c,ci){
      var x=Math.min(Math.max(c[0],vb[0]+6*k),vb[0]+vb[2]-lw-6*k),y=Math.min(Math.max(c[1],vb[1]+6*k),vb[1]+vb[3]-lh-6*k),sc=ci*.1;
      M.pois.forEach(function(q,qi){if(PX[qi]>x-m&&PX[qi]<x+lw+m&&PY[qi]>y-m&&PY[qi]<y+lh+m)sc+=qi===sel?6:3});
      // 왼쪽 아래의 키우기 단추, 오른쪽 아래의 내 위치 단추 밑으로는 넣지 않는다
      if(sc<bs){bs=sc;best=[x,y]}});
    if(bs<3)lab='<g style="pointer-events:none"><rect x="'+best[0]+'" y="'+best[1]+'" width="'+lw+'" height="'+lh+'" rx="'+(lh/2)+'" fill="var(--ink)"/><text x="'+(best[0]+lw/2)+'" y="'+(best[1]+lh/2+5.3*fs*k)+'" text-anchor="middle" font-size="'+(15*fs*k)+'" font-weight="700" fill="var(--on-blue)">'+esc(p.n)+'</text></g>'}
  return routeSvg()+s+dotSvg()+lab}
// 소리 기록이 있는 곳: 표시점 오른쪽에 물결 두 줄
function arc(x,y,r){var a=.62,dx=r*Math.cos(a),dy=r*Math.sin(a);return 'M'+(x+dx).toFixed(1)+' '+(y-dy).toFixed(1)+'A'+r.toFixed(1)+' '+r.toFixed(1)+' 0 0 1 '+(x+dx).toFixed(1)+' '+(y+dy).toFixed(1)}
function drawMap(){
  var k=unit(),box=$('mapBox'),svg=box.firstChild;
  if(!svg){box.innerHTML='<svg role="group" aria-label="추자도 지도와 관광지 위치" preserveAspectRatio="xMidYMid meet"><rect x="-500" y="-500" width="2000" height="1900" fill="var(--sea)"/>'+
    '<path d="'+M.land+'" fill="var(--land)" stroke="var(--shore)" stroke-linejoin="round" id="mLand"/>'+
    '<path d="'+M.pier+'" fill="none" stroke="var(--shore)" id="mPier"/>'+
    '<path d="'+M.road+'" fill="none" stroke="var(--road)" stroke-linecap="round" stroke-linejoin="round" id="mRoad"/>'+
    '<path d="'+M.trail+'" fill="none" stroke="var(--trail)" stroke-linecap="round" id="mTrail" opacity=".7"/><g id="mMarks"></g></svg>';svg=box.firstChild}
  svg.setAttribute('viewBox',vb.join(' '));
  $('mLand').setAttribute('stroke-width',1.4*k);$('mPier').setAttribute('stroke-width',1.6*k);$('mRoad').setAttribute('stroke-width',1.4*k);
  var t=$('mTrail');t.setAttribute('stroke-width',1.8*k);t.setAttribute('stroke-dasharray',(.1*k)+' '+(4.5*k));
  var ae=document.activeElement,fi=ae&&ae.getAttribute&&$('mMarks').contains(ae)?ae.getAttribute('data-i'):null;
  $('mMarks').innerHTML=marks();
  if(fi!==null){var fm=$('mMarks').querySelector('[data-i="'+fi+'"]');if(fm)fm.focus()}
}
function calm(){return window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches}
function segOn(){var sv=$('mapBox').firstChild;if(sv)sv.style.touchAction=zoom?'pan-y':'none';[].forEach.call($('zoom').children,function(b){b.setAttribute('aria-pressed',String(b.dataset.z===zoom))})}
function setZoom(z){zoom=z;segOn();setTimeout(zlim,460);
  var a=vb.slice(),b=Z[z],t0=null;cancelAnimationFrame(anim);
  if(calm()||$('v-map').hidden){vb=b.slice();drawMap();return}
  (function step(ts){if(t0===null)t0=ts;var u=Math.min(1,(ts-t0)/420),e=1-Math.pow(1-u,4);vb=a.map(function(v,i){return v+(b[i]-v)*e});drawMap();if(u<1)anim=requestAnimationFrame(step)})(performance.now())}
// 손으로 키우고 옮기기: + − 단추, 두 손가락, 마우스 끌기. 범위는 섬 둘레를 벗어나지 않게 잡는다.
function clampVb(){var w=Math.max(140,Math.min(M.w*1.15,vb[2])),h=w*vb[3]/vb[2];vb[2]=w;vb[3]=h;
  vb[0]=Math.max(-w*.5,Math.min(M.w-w*.5,vb[0]));vb[1]=Math.max(-h*.5,Math.min(M.h-h*.5,vb[1]))}
function zoomBy(f,cx,cy){cancelAnimationFrame(anim);zoom='';segOn();
  if(cx==null){cx=vb[0]+vb[2]/2;cy=vb[1]+vb[3]/2}
  var w=Math.max(140,Math.min(M.w*1.15,vb[2]*f)),r=w/vb[2];vb=[cx-(cx-vb[0])*r,cy-(cy-vb[1])*r,w,vb[3]*r];clampVb();drawMap();
  zlim()}
function zlim(){$('zin').setAttribute('aria-disabled',String(vb[2]<=141));$('zout').setAttribute('aria-disabled',String(vb[2]>=M.w*1.15-1))}
function panBy(dx,dy){cancelAnimationFrame(anim);if(zoom){zoom='';segOn()}vb[0]-=dx;vb[1]-=dy;clampVb();drawMap()}
function toMap(cx,cy){var b=$('mapBox').getBoundingClientRect(),k=unit();return [vb[0]+vb[2]/2+(cx-b.left-b.width/2)*k,vb[1]+vb[3]/2+(cy-b.top-b.height/2)*k]}
$('zin').onclick=function(){zoomBy(1/1.5)};$('zout').onclick=function(){zoomBy(1.5)};
(function(){var box=$('mapBox'),g=null,drag=null,moved=false;
  function two(e){var a=e.touches[0],b=e.touches[1];return {x:(a.clientX+b.clientX)/2,y:(a.clientY+b.clientY)/2,d:Math.hypot(a.clientX-b.clientX,a.clientY-b.clientY)||1}}
  var one=null,hs=null;
  box.addEventListener('touchstart',function(e){if(e.touches.length===2){g=two(e);one=null;e.preventDefault()}else if(e.touches.length===1){if(!zoom)one=[e.touches[0].clientX,e.touches[0].clientY];else hs=[e.touches[0].clientX,e.touches[0].clientY]}},{passive:false});
  box.addEventListener('touchmove',function(e){
    // 범위 단추로 맞춘 지도에서 한 손가락으로 옆으로 밀면 아무 일도 없으니, 방법을 한 줄로 알려 준다
    if(hs&&zoom&&e.touches.length===1){var h0=e.touches[0],hx=Math.abs(h0.clientX-hs[0]),hy=Math.abs(h0.clientY-hs[1]);if(hx>30&&hx>hy*1.5){hs=null;if(!geoOn)say('지도는 두 손가락으로 옮기거나, + 단추로 키운 뒤 한 손가락으로 옮길 수 있습니다.')}}
    if(one&&e.touches.length===1&&!zoom){var t=e.touches[0],dx=t.clientX-one[0],dy=t.clientY-one[1];if(!moved&&Math.hypot(dx,dy)<6)return;moved=true;e.preventDefault();var ku=unit();panBy(dx*ku,dy*ku);one=[t.clientX,t.clientY];return}
    if(!g||e.touches.length!==2)return;e.preventDefault();var n=two(e),k=unit(),c=toMap(n.x,n.y);
    panBy((n.x-g.x)*k,(n.y-g.y)*k);if(Math.abs(n.d/g.d-1)>.01)zoomBy(g.d/n.d,c[0],c[1]);g=n},{passive:false});
  box.addEventListener('touchend',function(e){if(e.touches.length<2)g=null;if(!e.touches.length)one=null});
  box.addEventListener('mousedown',function(e){if(e.button===0){drag=[e.clientX,e.clientY];moved=false}});
  addEventListener('mousemove',function(e){if(!drag)return;var dx=e.clientX-drag[0],dy=e.clientY-drag[1];if(!moved&&Math.hypot(dx,dy)<5)return;moved=true;var k=unit();panBy(dx*k,dy*k);drag=[e.clientX,e.clientY]});
  addEventListener('mouseup',function(){drag=null});
  box.addEventListener('click',function(e){if(moved){e.stopPropagation();moved=false}},true);
  box.addEventListener('keydown',function(e){var st={ArrowLeft:[40,0],ArrowRight:[-40,0],ArrowUp:[0,40],ArrowDown:[0,-40]}[e.key];
    if(st){e.preventDefault();var k=unit();panBy(st[0]*k,st[1]*k);var m=box.querySelector('[data-i="'+e.target.getAttribute('data-i')+'"]');if(m)m.focus()}
    else if(e.key==='+'||e.key==='='){zoomBy(1/1.5)}else if(e.key==='-'){zoomBy(1.5)}});
})();
function renderPicked(){
  var p=M.pois[sel],e=P[p.n]||{},g=ll(p),n=encodeURIComponent(p.n);
  $('picked').innerHTML='<div class="picked-top"><span class="no'+(p.v?'':' o')+'">'+(sel+1)+'</span><div><b>'+esc(p.n)+(p.v?' <span class="tag">'+esc(p.v)+'</span>':'')+'</b><span class="sub">'+esc(desc(p))+'</span></div></div>'+
    (p.d?'<p class="lead">'+esc(p.d)+'</p>':'')+(e.snd?'<p class="lead snd"><b>들리는 소리</b> '+esc(e.snd)+'</p>':'')+
    (p.approx?'<p class="note">이곳은 위치가 추정이라 길찾기는 근처까지 안내합니다.</p>':'')+
    '<div class="btns"><a class="btn" href="#place-'+(sel+1)+'">자세히 보기</a><a class="btn line" href="https://map.kakao.com/link/to/'+n+','+g[0].toFixed(6)+','+g[1].toFixed(6)+'" target="_blank" rel="noopener">카카오맵 길찾기</a></div>';
  geoMsg()}
function pickPlace(i,fromList){sel=i;store('sinyang.sel',String(i));var p=M.pois[i];if(!fromList&&cur==='map')try{history.replaceState(null,'','#map-'+(i+1))}catch(x){}if(fromList){var z=p.v?'sy':p.isl==='상추자'?'sang':'ha';if(z!==zoom){zoom=z;vb=Z[z].slice();segOn()}}
  if(!$('v-map').hidden){drawMap();if(!fromList&&document.activeElement&&document.activeElement.closest&&document.activeElement.closest('#mapBox')){var m=$('mapBox').querySelector('[data-i="'+i+'"]');if(m)m.focus({preventScroll:true})}}renderPicked();
  // 설명이 화면 아래로 밀려 있으면 보이는 데까지만 올린다
  if(!fromList&&cur==='map'){var t=$('picked').firstChild,tb=document.querySelector('.tabs');if(t){var over=t.getBoundingClientRect().bottom-(window.innerHeight-(tb?tb.offsetHeight:0))+12;if(over>0)window.scrollBy(0,over)}}}
// 누른 곳에서 가장 가까운 표시점을 고른다(누르는 범위가 겹쳐도 가까운 쪽이 이긴다)
function nearMark(e){var best=null,bd=26*26;[].forEach.call($('mapBox').querySelectorAll('.mk circle:first-child'),function(c){var r=c.getBoundingClientRect(),dx=r.left+r.width/2-e.clientX,dy=r.top+r.height/2-e.clientY,d=dx*dx+dy*dy;if(d<bd){bd=d;best=c.parentNode}});return best}
function mapPick(e){var g=e.type==='click'?nearMark(e):null;if(!g)g=e.target.closest&&e.target.closest('[data-i]');if(!g)return;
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
var rkey='';
function calcRoute(){if(!geoOn||!inside()){RT=null;routePts=null;rkey='';return}
  var key=sel+'|'+me.lat.toFixed(5)+'|'+me.lon.toFixed(5);if(key===rkey)return;rkey=key;RT=null;routePts=null;gprep();
  var p=M.pois[sel],a=xy(me.lat,me.lon),b=[p.x,p.y],r=gpath(gnear(a[0],a[1]),gnear(b[0],b[1]));if(!r)return;
  var pts=[a].concat(r.map(function(k){return [NX[k],NY[k]]})).concat([b]),Ln=0;
  for(var k=1;k<pts.length;k++)Ln+=Math.hypot(pts[k][0]-pts[k-1][0],pts[k][1]-pts[k-1][1]);
  RT=Ln*GEO.MU;routePts=pts}
function routeSvg(){calcRoute();if(!routePts)return '';var k=unit(),d=routePts.map(function(q,i){return (i?'L':'M')+q[0].toFixed(1)+' '+q[1].toFixed(1)}).join('');
  return '<g style="pointer-events:none"><path d="'+d+'" fill="none" stroke="var(--bg)" stroke-width="'+(7*k)+'" stroke-linecap="round" stroke-linejoin="round"/><path d="'+d+'" fill="none" stroke="var(--blue)" stroke-width="'+(3.5*k)+'" stroke-linecap="round" stroke-linejoin="round"/></g>'}
function dotSvg(){if(!geoOn||!inside())return '';var q=xy(me.lat,me.lon),k=unit(),r=Math.max(12*k,Math.min(60,(me.acc||30)*GEO.K/111320/GEO.C));
  return '<g style="pointer-events:none"><circle cx="'+q[0]+'" cy="'+q[1]+'" r="'+r+'" fill="var(--blue)" opacity=".16"/><circle cx="'+q[0]+'" cy="'+q[1]+'" r="'+(7*k)+'" fill="var(--blue)" stroke="var(--bg)" stroke-width="'+(2.5*k)+'"/></g>'}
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
    function(e){geoStop(e.code===1?'위치 권한이 꺼져 있습니다. 휴대폰 설정에서 위치 권한을 켜 주세요.':'위치를 찾지 못했습니다. 잠시 뒤 다시 눌러 주세요.')},
    {enableHighAccuracy:true,maximumAge:15000,timeout:20000})}
$('me').onclick=function(){if(geoOn){geoStop();return}if(agreed){geoStart();return}
  var a=$('askBox');if(a.firstChild)return;
  a.innerHTML='<div class="ask" role="group" aria-label="위치 정보 이용 동의"><p><b>위치 정보를 쓸까요?</b><br>지도에 지금 계신 곳을 표시하고 관광지까지 길을 그리는 데만 씁니다. 휴대폰 밖으로 보내거나 저장하지 않으며, 단추를 다시 누르면 멈춥니다.</p><div class="btns"><button class="btn" id="askOk">동의하고 내 위치 보기</button><button class="btn line" id="askNo">취소</button></div></div>';
  function shut(){a.innerHTML='';$('me').focus()}
  $('askOk').focus();$('askOk').onclick=function(){agreed=true;shut();geoStart()};$('askNo').onclick=shut;
  a.firstChild.addEventListener('keydown',function(e){if(e.key==='Escape')shut()})};

/* ───── 관광지 ───── */
var pf='all',PG=[['sy','신양2리',function(p){return !!p.v}],['ha','하추자도',function(p){return !p.v&&p.isl==='하추자'}],['sang','상추자도',function(p){return !p.v&&p.isl==='상추자'}]];
function renderList(){
  var h='';
  PG.forEach(function(g){if(pf!=='all'&&pf!==g[0])return;var rows='',n=0;
    M.pois.forEach(function(p,i){if(!g[2](p))return;n++;var e=P[p.n]||{};
      rows+='<li><a href="#place-'+(i+1)+'"><span class="thumb">'+(e.th?'<img src="'+e.th+'" alt="" width="56" height="56" loading="lazy" decoding="async">':'')+'<span class="no'+(p.v?'':' o')+'">'+(i+1)+'</span></span>'+
        '<span class="grow"><b>'+esc(p.n)+(e.snd?'<span class="tag">소리</span>':'')+'</b><small>'+CN[p.c]+(p.ele?' · 해발 '+Math.round(+p.ele)+' m':'')+(p.approx?' · 위치 추정':'')+'</small></span><i class="chev"></i></a></li>'});
    h+='<section><h2 class="h">'+g[1]+' <span class="sub">'+n+'곳</span></h2><ul class="rows plist">'+rows+'</ul></section>'});
  $('pgroups').innerHTML=h;var shown=$('pgroups').querySelectorAll('li').length;$('placeCount').textContent=pf==='all'?'모두 '+M.pois.length+'곳':M.pois.length+'곳 가운데 '+shown+'곳';$('moreSec').hidden=pf==='ha'||pf==='sang';
  [].forEach.call($('pfilter').children,function(b){b.setAttribute('aria-pressed',String(b.dataset.g===pf))})}
$('pfilter').addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;pf=b.dataset.g;renderList();try{history.replaceState(null,'','#places'+(pf==='all'?'':'-'+pf))}catch(x){}});
var BACK='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg>';
function renderPlace(i){
  var p=M.pois[i],e=P[p.n]||{},g=ll(p),n=encodeURIComponent(p.n),at=g[0].toFixed(6)+','+g[1].toFixed(6),h='';
  h+='<div class="bar"><a class="link back" href="#places'+(pf==='all'?'':'-'+pf)+'">'+BACK+'관광지</a><a class="link" href="#info">이용 안내</a></div>';
  if(e.ph)h+='<div class="photos'+(e.ph.length>1?' many':'')+'">'+e.ph.map(function(q){return '<figure><img src="'+q.s+'" alt="'+esc(q.a)+'" decoding="async"><figcaption>'+esc(q.a)+' · 사진 한국관광공사</figcaption></figure>'}).join('')+'</div>';
  h+='<section><h1 class="title" tabindex="-1">'+esc(p.n)+(p.v?' <span class="tag">'+esc(p.v)+'</span>':'')+'</h1>';
  if(e.info)h+='<dl class="kv">'+e.info.map(function(r){return '<dt>'+esc(r[0])+'</dt><dd>'+esc(r[1])+'</dd>'}).join('')+(e.snd?'<dt>들리는 소리</dt><dd>'+esc(e.snd)+'</dd>':'')+'</dl>';
  h+='</section>';
  if(e.t)h+='<section class="prose">'+e.t.map(function(x){return '<p>'+esc(x)+'</p>'}).join('')+'</section>';
  h+='<section><div class="btns"><button class="btn" id="toMap">지도에서 보기</button><a class="btn line" href="https://map.kakao.com/link/to/'+n+','+at+'" target="_blank" rel="noopener">카카오맵 길찾기</a>'+
    (e.vj?'<a class="btn line" href="'+esc(e.vj)+'" target="_blank" rel="noopener">비짓제주에서 사진 보기</a>':'')+'</div>'+
    (p.approx?'<p class="note">이곳은 위치가 추정이라 길찾기는 근처까지 안내합니다.</p>':'')+
    (e.src?'<p class="note">자료: '+esc(e.src.join(', '))+'</p>':'')+'</section>';
  $('v-place').innerHTML=h;
  $('toMap').onclick=function(){location.hash='map-'+(i+1)};
}
function renderMissing(){
  $('v-place').innerHTML='<div class="bar"><a class="link back" href="#places">'+BACK+'관광지</a></div><section><h1 class="title" tabindex="-1">찾는 곳이 없습니다</h1><p class="lead">주소가 바뀌었거나 잘못 들어온 것 같습니다. 관광지 목록에서 다시 골라 주세요.</p><div class="btns"><a class="btn" href="#places">관광지 목록 보기</a></div></section>'}


/* ───── 화면 이동 ───── */
var VIEWS=['home','map','ferry','places','place','info'],NAMES={home:'홈',map:'소리 지도',ferry:'뱃길',places:'관광지',info:'이용 안내'},cur=null,curHash='',from='home',fromHash='home',fromName='홈',SY={},first=true;
var cameIn=false,toOp=false;
// 홈의 큰 단추는 오늘 다니는 배(없으면 보던 배)의 뱃길로 간다
$('homeGo').addEventListener('click',function(){function on(s){var k=shipState(s).kind;return !isStale()&&(k==='sail'||k==='part')}var i=D.ships.findIndex(on);if(i>=0&&!on(D.ships[ship])){ship=i;store('sinyang.ship',String(i))}});
[].forEach.call(document.querySelectorAll('.toop'),function(a){a.addEventListener('click',function(){toOp=true;if(a.id==='homeCall'){var i=D.ships.findIndex(function(s){return shipState(s).kind==='shut'});if(i>=0){ship=i;store('sinyang.ship',String(i))}}})});
$('infoBack').addEventListener('click',function(e){if(cameIn){e.preventDefault();history.back()}});
function route(){
  var h=location.hash.slice(1),m=/^place-(\d+)$/.exec(h),pm=/^places-(sy|ha|sang)$/.exec(h),mm=/^map-(\d+)$/.exec(h),v=m?'place':pm?'places':mm?'map':h,idx=m?+m[1]-1:-1;
  if(v==='places'){var want=pm?pm[1]:'all';if(want!==pf){pf=want;renderList()}}
  if(VIEWS.indexOf(v)<0||(v==='place'&&!m))v='home';
  if(cur)SY[cur]=window.scrollY;
  // 약속대로 지도 화면을 떠나면 위치 확인을 멈춘다
  if(cur==='map'&&v!=='map'&&geoOn)geoStop('다른 화면에 다녀와서 위치 확인을 멈췄습니다. 다시 보려면 "내 위치"를 누르세요.');
  // 이용 안내에서 돌아갈 곳: 바로 앞에 보던 화면 그대로
  if(v==='info'&&!cur)cameIn=false;
  if(v==='info'&&cur&&cur!=='info'){cameIn=true;from=cur==='place'?'places':cur;fromHash=curHash||'home';fromName=cur==='place'?document.title.split(' · ')[0]:NAMES[cur]}
  VIEWS.forEach(function(k){$('v-'+k).hidden=k!==v});
  var tab=v==='place'?'places':v==='info'?from:v;
  [].forEach.call(document.querySelectorAll('.tabs a'),function(a){if(a.dataset.tab===tab)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current')});
  var name=NAMES[v];
  if(v==='place'){if(M.pois[idx]){renderPlace(idx);name=M.pois[idx].n}else{renderMissing();name='찾는 곳이 없습니다'}}
  if(v==='map'){if(mm&&M.pois[+mm[1]-1]&&+mm[1]-1!==sel)pickPlace(+mm[1]-1,true);else if(mm&&M.pois[+mm[1]-1]&&cur!=='map'){var q=M.pois[sel],z=q.v?'sy':q.isl==='상추자'?'sang':'ha';zoom=z;vb=Z[z].slice()}
    segOn();drawMap();zlim();renderPicked()}
  if(v==='ferry')renderFerry();
  if(v==='info'){var b=$('infoBack');b.href='#'+fromHash;b.lastChild.textContent=fromName}
  if(v==='home')renderHome();
  document.title=v==='home'?'신양愛소리 · 추자도 신양2리':name+' · 신양愛소리';
  // 목록에서 상세로 갔다 돌아오면 보던 자리로
  window.scrollTo(0,v==='places'&&cur==='place'?SY.places||0:0);
  var mv=$('v-'+v);mv.setAttribute('aria-label',name);if(!first){mv.tabIndex=-1;try{mv.focus({preventScroll:true})}catch(e){}}
  if(v==='ferry'&&toOp){var os=$('opSec');if(os&&!os.hidden)os.scrollIntoView()}toOp=false;
  first=false;cur=v;curHash=h;chip();
}
addEventListener('hashchange',route);
function renderAll(){renderHome();renderFerry();tuneSound();listenLabel()}

/* ───── 새 자료 받기: 열 때와 다시 화면에 나올 때. 받으면 그 자리에서 다시 그린다. ───── */
var lastTry=0,busy=false,toastT=null;
function toast(t){var e=$('toast');e.textContent=t;e.classList.add('on');clearTimeout(toastT);toastT=setTimeout(function(){e.classList.remove('on')},4200)}
function get(u){var c=window.AbortController?new AbortController():null,t=setTimeout(function(){c&&c.abort()},8000);
  return fetch(u+'?t='+Date.now(),{cache:'no-store',signal:c?c.signal:undefined}).then(function(r){clearTimeout(t);return r.ok?r.json():null}).catch(function(){clearTimeout(t);return null})}
// force: 사람이 "새로 받기"를 누른 경우. 결과를 글로 알려 준다.
function check(force){var now=Date.now();if(busy||!window.fetch)return;if(force!==true&&now-lastTry<10*60e3)return;lastTry=now;
  function fail(t){lastFail=true;renderAll();toast(t)}
  if(force===true&&navigator.onLine===false){fail('인터넷에 연결되어 있지 않아 새 자료를 받지 못했습니다.');return}
  busy=true;RB.forEach(function(b){b.setAttribute('aria-disabled','true')});if(force===true)toast('새 자료를 확인하고 있습니다…');
  Promise.all(LIVE_URLS.map(get)).then(function(rs){busy=false;RB.forEach(function(b){b.removeAttribute('aria-disabled')});
    var got=rs.filter(valid).sort(function(a,b){return a.fetched<b.fetched?1:-1})[0];
    if(got){lastFail=false;if(got.fetched>D.live.fetched){D.live=got;store(KEY,JSON.stringify(got));renderAll();if(force===true)toast(ftime()+' 자료로 바꿨습니다.')}
      else{renderAll();if(force===true)toast('지금 보이는 '+ftime()+' 자료가 가장 새것입니다.')}}
    else if(force===true)fail('새 자료를 받지 못했습니다. 잠시 뒤 다시 눌러 주세요.');
    // 누른 단추가 사라졌으면(받고 나서 상자가 닫히면) 답 문장으로 초점을 옮긴다
    if(pressed&&pressed.offsetParent===null){var ha=$(cur==='ferry'?'vLabel':'homeAnswer');if(ha){ha.tabIndex=-1;try{ha.focus({preventScroll:true})}catch(e){}}}pressed=null})}
var pressed=null;
var RB=[].slice.call(document.querySelectorAll('[data-refresh]'));RB.forEach(function(b){b.onclick=function(){if(b.getAttribute('aria-disabled')!=='true'){pressed=b;check(true)}}});
// 안드로이드 앱이 화면으로 돌아올 때 부른다(MainActivity.onResume)
window.__liveCheck=check;
// 켜 둔 채 시간이 흐르면 '지금'이 낡는다: 화면에 다시 나올 때와 5분마다 다시 그린다
document.addEventListener('visibilitychange',function(){if(!document.hidden){check();renderAll()}});
setInterval(function(){if(!document.hidden)renderAll()},5*60e3);
setTimeout(function(){var q=D.ships.slice(),ric=window.requestIdleCallback||function(f){setTimeout(f,400)};(function nx(){var s=q.shift();if(s)ric(function(){calcAcc(s);nx()})})()},6000);

/* ───── 시작 화면: 파란 점이 낱말을 한 줄씩 밀어 낸다. 열 때마다, 약 2.6초, 누르면 닫힌다. ───── */
function splash(){
  var NAME='신양愛소리',ROWS=[['파도','var(--wave-1)'],['바람','var(--wave-2)'],['뱃길','var(--wave-3)'],[NAME,'var(--blue)']];
  var s=document.createElement('div');s.id='splash';s.setAttribute('role','img');s.setAttribute('aria-label','파도, 바람, 뱃길. '+NAME+', 추자도 신양2리의 바다 소리와 뱃길');
  s.innerHTML='<div class="sp-stack" aria-hidden="true">'+ROWS.map(function(r){return '<div class="sp-row" style="--c:'+r[1]+'"><span class="sp-clip"><span class="sp-word">'+r[0]+'</span></span></div>'}).join('')+'<p class="sp-sub">추자도 신양2리의 바다 소리와 뱃길</p></div>';
  document.body.appendChild(s);
  var stack=s.querySelector('.sp-stack'),rows=[].slice.call(s.querySelectorAll('.sp-row')),sub=s.querySelector('.sp-sub');
  var dot=document.createElement('span');dot.className='sp-dot';rows[0].appendChild(dot);
  var opened=[],gone=false,timers=[];
  function size(){var w=0;rows.forEach(function(r){w=Math.max(w,r.querySelector('.sp-word').offsetWidth)});stack.style.width=Math.ceil(Math.max(w+dot.offsetWidth,sub.offsetWidth))+'px';
    opened.forEach(function(i){rows[i].querySelector('.sp-clip').style.width=rows[i].querySelector('.sp-word').offsetWidth+'px'})}
  function later(f,ms){timers.push(setTimeout(function(){if(!gone)f()},ms))}
  var back=[document.querySelector('.app'),document.querySelector('.tabs')];back.forEach(function(e){e.inert=true});
  function onKey(e){if(e.key==='Escape'||e.key==='Enter'||e.key===' '){e.preventDefault();close()}}
  document.addEventListener('keydown',onKey);
  function close(){if(gone)return;gone=true;timers.forEach(clearTimeout);document.removeEventListener('keydown',onKey);back.forEach(function(e){e.inert=false});s.classList.add('out');setTimeout(function(){if(s.parentNode)s.parentNode.removeChild(s)},320)}
  function open(i){rows[i].appendChild(dot);opened.push(i);var c=rows[i].querySelector('.sp-clip');c.offsetWidth;c.style.width=rows[i].querySelector('.sp-word').offsetWidth+'px'}
  s.addEventListener('click',close);size();
  if(calm()){dot.classList.add('on');rows.forEach(function(_,i){open(i)});sub.classList.add('on');later(close,1400);return}
  var t=50;later(function(){dot.classList.add('on')},t);t+=250;
  rows.forEach(function(_,i){later(function(){open(i)},t);t+=i<rows.length-1?420:220});
  later(function(){sub.classList.add('on')},t);t+=800;later(close,t);
  if(document.fonts&&document.fonts.ready)document.fonts.ready.then(function(){if(!gone)size()});
}

$('infoPlaces').textContent=M.pois.length+'곳의 설명과 가는 길을 봅니다. 사진은 '+M.pois.filter(function(p){return (P[p.n]||{}).ph}).length+'곳에 있습니다.';
listenLabel();renderList();renderHome();route();
try{splash()}catch(e){}
check();
})();
