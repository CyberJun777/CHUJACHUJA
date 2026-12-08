#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""신양愛소리 v1.8: 가독성·직관성 위주 화면 개편.

v1.7 화면 파일 위에 CSS와 보조 스크립트만 덧붙인다(원본 스크립트·자료·ID는 그대로).
사용: python3 ui_extra.py 입력.html 출력.html

바뀌는 것
- 위쪽 고정 띠: 앱 이름(愛는 빨간색)과 "물어보기" 단추. 떠 있던 물어보기 단추는 없앰.
- 아래 탭 5개: 홈·소리 지도·배 운항·관광지·안내. 한 줄 이름, 선 그림, 지금 탭 강조.
- 글 줄이기: 설명·출처·계산 방법은 "자세히"로 접고, 화면에는 결론만 남김.
- 관광지 탭: 목록 → 고른 곳 설명으로 넘어가는 두 단계 화면.
- 배 운항: 바로가기 띠(오늘·확률·바다·예보·기록), 지난 기록 묶음은 접어 둠.
- 글자 크기와 색 대비를 키우고, 낱말 중간에서 줄이 끊기지 않게 함.
"""
import sys, os, base64

# 도양님이 준 손글씨 로고(2026-12-02). 흰 바탕을 투명하게 바꿔 담아 둔 파일.
LOGO = 'data:image/png;base64,' + base64.b64encode(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'logo_sinyang.png'), 'rb').read()).decode()

CSS = r"""
:root{--muted:#44546a;--ux-red:#d92d2a;--ux-bar:56px}
body{font-size:16px;word-break:keep-all;overflow-wrap:anywhere}
.ux-ae{color:var(--ux-red)}

/* 위쪽 고정 띠 */
#uxBar{position:fixed;z-index:25;top:0;left:0;right:0;max-width:520px;margin:0 auto;height:var(--ux-bar);display:flex;align-items:center;justify-content:space-between;gap:12px;padding:0 max(16px,env(safe-area-inset-right)) 0 max(16px,env(safe-area-inset-left));background:#fff;border-bottom:1px solid var(--line)}
#uxBar .ux-brand{border:0;background:none;padding:8px 4px 8px 0;font:800 22px/1 var(--font);letter-spacing:-.03em;color:var(--hero);cursor:pointer;min-height:44px}
#uxAsk{display:inline-flex;align-items:center;gap:6px;min-height:40px;padding:0 14px 0 11px;border:1.5px solid var(--hero);border-radius:999px;background:#fff;color:var(--hero);font:700 15px/1 var(--font);cursor:pointer}
#uxAsk svg{width:20px;height:20px}
#sybot-fab{display:none!important}
/* 로고와 오른쪽 바람 효과 */
.ux-logo{display:inline-flex;align-items:center;gap:.12em;line-height:0}
.ux-logo img{display:block;height:1em;width:3.29em}
.ux-wind{display:block;width:1.15em;height:.85em;overflow:visible;margin-left:.04em}
.ux-wind path{fill:none;stroke:#3e8a4e;stroke-width:6;stroke-linecap:round;stroke-dasharray:46 54;stroke-dashoffset:46;opacity:0;animation:uxWind 2.2s cubic-bezier(.35,0,.25,1) infinite}
.ux-wind path:nth-child(2){animation-delay:.7s;stroke:#7dbb8a}
.ux-wind path:nth-child(3){animation-delay:1.4s}
@keyframes uxWind{0%{stroke-dashoffset:46;opacity:0}12%{opacity:1}75%{opacity:1}100%{stroke-dashoffset:-54;opacity:0}}
@media (prefers-reduced-motion:reduce){.ux-wind path{animation:none;stroke-dasharray:none;opacity:.8}}
#uxBar .ux-logo{font-size:32px}
/* 시작 화면 (도양님이 준 시안: 초록 바탕, 소리 동심원, 헤드폰, 소리 막대, 로고) */
#splash.ux-sp{background:#3e8a4e;color:#fff;justify-content:center;gap:0}
#splash.ux-sp>*:not(.ux-spw){display:none!important}
.ux-spw{display:flex;flex-direction:column;align-items:center;width:min(86vw,360px)}
.ux-ring{position:relative;width:min(74vw,300px);aspect-ratio:1;display:grid;place-items:center}
.ux-ring i{position:absolute;inset:0;border:2.5px dashed rgba(255,255,255,.75);border-radius:50%}
.ux-ring i:nth-child(2){inset:13%;border-color:rgba(255,255,255,.6)}
.ux-ring i:nth-child(3){inset:26%;border-color:rgba(255,255,255,.45)}
.ux-ring b{position:relative;width:34%;aspect-ratio:1;border-radius:50%;background:#e8f1ea;display:grid;place-items:center;box-shadow:0 0 0 0 rgba(255,255,255,.35)}
.ux-ring b svg{width:52%;height:52%;fill:none;stroke:#2f7a40;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round}
.ux-bars{display:flex;align-items:center;gap:5px;height:46px;margin:18px 0 14px}
.ux-bars i{width:4px;border-radius:3px;background:#fff;opacity:.9;height:var(--h)}
.ux-bars i.d{width:5px;height:5px;border-radius:50%;opacity:.7}
.ux-pill{background:#fff;border-radius:22px;padding:12px 26px;line-height:0}
.ux-pill img{height:52px;width:auto;display:block}
.ux-tag{margin-top:14px;padding:7px 20px;border-radius:999px;background:#fff;color:#2f7a40;font:800 14px/1 var(--font);letter-spacing:.04em}
.ux-sub{margin-top:18px;color:#fff;font:700 16px/1.4 var(--font);letter-spacing:-.01em}
@media (prefers-reduced-motion:no-preference){
 .ux-ring i{animation:uxRing 2.6s ease-out infinite}
 .ux-ring i:nth-child(2){animation-delay:.25s}.ux-ring i:nth-child(3){animation-delay:.5s}
 .ux-ring b{animation:uxPulse 1.6s ease-out infinite}
 .ux-bars i:not(.d){transform-origin:center;animation:uxBar .9s ease-in-out infinite alternate;animation-delay:calc(var(--k)*-.11s)}
 .ux-spw{animation:uxIn .5s cubic-bezier(.2,.8,.2,1) both}
}
@keyframes uxRing{0%{transform:scale(.92);opacity:.4}40%{opacity:1}100%{transform:scale(1.04);opacity:.55}}
@keyframes uxPulse{0%{box-shadow:0 0 0 0 rgba(255,255,255,.4)}100%{box-shadow:0 0 0 18px rgba(255,255,255,0)}}
@keyframes uxBar{from{transform:scaleY(.35)}to{transform:scaleY(1)}}
@keyframes uxIn{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
.app{padding-top:calc(var(--ux-bar) + 6px)}
@media (min-width:521px){#uxBar{top:20px;border-radius:26px 26px 0 0;max-width:480px}}
.view>.back:first-child,.view:not(#view-home)>.back:first-child{display:none}

/* 아래 탭 */
.bottom-nav{grid-template-columns:repeat(5,minmax(0,1fr));gap:2px;padding-top:6px;padding-bottom:calc(6px + env(safe-area-inset-bottom,0px));background:#fff;backdrop-filter:none}
.bottom-nav button{min-height:58px;gap:4px;font-size:13px;color:#5a6779;border-radius:12px;background:transparent!important;position:relative}
.bottom-nav button b{font-weight:600;white-space:nowrap}
.bottom-nav .menu-icon{width:52px;height:28px;border-radius:999px;background:transparent;color:inherit}
.bottom-nav .menu-icon svg{width:24px;height:24px;fill:none;stroke:currentColor;stroke-width:1.9;stroke-linecap:round;stroke-linejoin:round}
.bottom-nav button[aria-current="page"]{color:var(--hero)}
.bottom-nav button[aria-current="page"] b{font-weight:800}
.bottom-nav button[aria-current="page"] .menu-icon{background:var(--sea-soft)}
.bottom-nav button:focus-visible{outline:2px solid var(--hero);outline-offset:-2px}

/* 글자 */
h2{font-size:19px}
.view:not(#view-home)>.vt,.vt{font-size:26px}
p,.px-t{font-size:16px;line-height:1.65}
.sub,.hint{font-size:15px}
.app .pill,.app .shipnow .pill{font-size:14.5px;padding:4px 11px}
.app .section-kicker,.app .sx-k{font-size:15px}
.app .shipnow .why{font-size:14.5px}
.app .shipnow .sched-more .sr small{font-size:14px}
.app .shipnow .sched-more .ss{font-size:14px}
.app .shipnow .sched-more li,.app .shipnow .sched-more .sr{font-size:15px}
.view>.vt,.view>header{margin-top:6px!important}
.lg,.lg span{font-size:14.5px}
#ships small{font-size:13.5px}
#months div,#months em{font-size:12.5px}
.facts span,.axis,figcaption,.legend{font-size:14px}
.app .live-stale,#view-ferry .live-stale{align-self:flex-start;margin:0 0 0 2px;padding:6px 12px;border-radius:999px;font-size:14.5px;font-weight:600;line-height:1.3}
.cta{min-height:52px;font-size:17px}
.seg button{min-height:48px;font-size:15px}

/* 접어 둔 설명 */
details.ux-more{margin:0;font-size:15px}
details.ux-more>summary{list-style:none;cursor:pointer;display:inline-flex;align-items:center;gap:4px;min-height:44px;padding:0 2px;color:var(--hero);font-weight:700;font-size:15px}
details.ux-more>summary::-webkit-details-marker{display:none}
details.ux-more>summary::after{content:"";width:8px;height:8px;border-right:2px solid currentColor;border-bottom:2px solid currentColor;transform:rotate(45deg) translateY(-2px);margin-left:4px;transition:transform .15s}
details.ux-more[open]>summary::after{transform:rotate(-135deg) translateY(-2px)}
details.ux-more>*:not(summary){margin-top:6px}

/* 홈 */
.top{padding:20px 22px 84px;border-radius:22px}
.top h1{font-size:0;gap:0}
.top h1,.top h1 small{display:none}
.top .now{margin-top:0;font-size:18px;font-weight:800;line-height:1.4;letter-spacing:-.02em}
.home-intro.sx p{display:none}
.home-intro.sx h2{font-size:24px;line-height:1.35}
.home-intro .section-kicker,.sx-k{font-size:15px}
#sxNow{gap:14px}
#sxNow .ux-meters{display:grid;grid-template-columns:1fr 1fr;gap:10px}
#sxNow .sx-m{display:flex;flex-direction:column;align-items:flex-start;gap:8px;margin:0;padding:14px;border:1px solid var(--line);border-radius:14px;background:#f7faff}
#sxNow .sx-m>b{font-size:15px;color:var(--muted)}
#sxNow .sx-bars{width:84px;height:30px}
#sxNow .sx-m>span:last-child{font-size:24px;font-weight:800;color:var(--ink);line-height:1.2}
#sxNow .sx-m small{display:block;margin-top:4px;font-size:15px;font-weight:500;color:var(--muted)}
#sxNow .sx-rec{font-size:16px;margin:0}
#sxNow>.sx-note{font-size:16px}
#sxNow h3{font-size:18px;margin:6px 0 0}
#sxNow .sx-go button{min-height:56px}
#sxNow .sx-go small,#sxNow .sx-go p{display:none}
#sxNow .sx-go b,#sxNow .sx-go strong{font-size:17px}
.home-now h2{font-size:21px}
.shipnow>li>.pill{align-self:start;margin-top:2px}
.shipnow>li>div>b:first-child,.shipnow>li>div>strong:first-child{font-size:19px}
.shipnow>li>div,.shipnow>li>div small,.shipnow>li>div span{font-size:14.5px}
.shipnow .reason>b{font-size:15.5px}
.shipnow .reason span,.shipnow .reason strong{font-size:14.5px}
.home-source{display:none}
#sxStay ul li:nth-child(n+2){display:none}
#sxStay ul{list-style:none;padding:0;margin:0}
#sxStay li{font-size:16px}
#sxStay h2{font-size:23px}
#sxStay .sx-two button{min-height:50px;font-size:16px}

/* 소리 지도 · 관광지 */
#uxChips{display:flex;gap:8px;overflow-x:auto;padding:2px 2px 6px;margin:0 -2px;scrollbar-width:none;-webkit-overflow-scrolling:touch}
#uxChips::-webkit-scrollbar{display:none}
#uxChips button{flex:none;display:inline-flex;align-items:center;gap:6px;min-height:44px;padding:0 14px 0 8px;border:1px solid var(--line);border-radius:999px;background:#fff;color:var(--ink);font:600 15px/1 var(--font);cursor:pointer}
#uxChips button i{display:grid;place-items:center;width:26px;height:26px;border-radius:50%;color:#fff;font-style:normal;font-size:13px;font-weight:700}
#uxChips button[aria-pressed="true"]{border-color:var(--hero);background:var(--sea-soft);color:var(--hero)}
body[data-ux="places"] #view-map>#zoom,body[data-ux="places"] #view-map>.nv-bar,body[data-ux="places"] #view-map>#map-full,body[data-ux="places"] #view-map>.lg,body[data-ux="places"] #uxChips{display:none}
body[data-ux="places"]:not(.ux-pdetail) #view-map>section.ux-picksec{display:none}
body[data-ux="places"].ux-pdetail #view-map>section.ux-listsec{display:none}
body[data-ux="map"] #view-map>section.ux-listsec{display:none}
body[data-ux="map"] #toList{display:none}
#toList{order:-1;align-self:flex-start;min-height:44px;font-size:16px;font-weight:700;color:var(--hero);background:none;border:0;padding:0}
.pick b{font-size:21px}
.pick>span{font-size:15px}
.nv-go small{display:none}
.nv-go a{min-height:48px;font-size:15.5px}
.pick .sx h3{font-size:16px}
.pick .sx p{font-size:16px}
.pick .sx small{display:none}
.pick .sx .sx-slot small{display:block;font-size:14.5px}
.px-info{font-size:15.5px}
.px-src{font-size:14px}
.px-cap,.px figcaption{font-size:14px}
#sx-listen-note{font-size:14.5px}
.plist button{min-height:60px}
.plist button>span{font-size:17px}
.plist button small{font-size:14.5px}
.plist h3{font-size:16px}

/* 배 운항 */
#view-ferry>header .sub:not(#today){display:none}
.sx-safe{display:none}
#uxJump{position:sticky;top:var(--ux-bar);z-index:15;display:flex;gap:6px;overflow-x:auto;margin:0 -16px;padding:8px 16px;background:#fff;border-bottom:1px solid var(--line);scrollbar-width:none}
#uxJump::-webkit-scrollbar{display:none}
#uxJump button{flex:none;min-height:40px;padding:0 14px;border:1px solid var(--line);border-radius:999px;background:#fff;color:var(--ink);font:600 15px/1 var(--font);cursor:pointer}
#uxJump button.on{background:var(--hero);border-color:var(--hero);color:#fff}
.verdict .label{font-size:23px}
.verdict .basis{font-size:16px}
.seanow dl,.seanow .wb{font-size:15.5px}
.fc button{font-size:15px;grid-template-columns:4.4em 1fr auto;min-height:56px}
.fc .w,.fc .w b{font-size:14.5px}
.fc .d small{font-size:14px}
.fc .p{font-size:20px}
.sched li{font-size:16px}
.ux-group{margin:10px 4px 0;font-size:15px;font-weight:700;color:var(--muted)}
section.ux-fold{position:relative;overflow:hidden}
section.ux-fold>h2{cursor:pointer;display:flex;justify-content:space-between;align-items:center;gap:12px;margin:0;min-height:28px}
section.ux-fold>h2::after{content:"";flex:none;width:9px;height:9px;border-right:2.5px solid var(--hero);border-bottom:2.5px solid var(--hero);transform:rotate(45deg);margin-right:4px;transition:transform .15s}
section.ux-fold.open>h2::after{transform:rotate(-135deg)}
section.ux-fold:not(.open)>:not(h2){position:absolute!important;left:20px;right:20px;top:0;visibility:hidden;pointer-events:none}
.ux-ver{text-align:center;color:var(--muted);font-size:14px;margin:4px 0 0}
@media (prefers-reduced-motion:reduce){*{scroll-behavior:auto!important}}
"""

JS = r"""
(function(){
var LOGO='@@LOGO@@';
var WIND='<svg class="ux-wind" viewBox="0 0 64 48" aria-hidden="true"><path d="M4 14 H40 c8 0 10-10 3-10"/><path d="M4 26 H52 c9 0 11 12 3 12"/><path d="M10 38 H30"/></svg>';
var LOGOH='<span class="ux-logo"><img src="'+LOGO+'" alt="신양愛소리">'+WIND+'</span>';
/* 시작 화면: 도양님이 준 시안대로 다시 그린다(닫히는 시간·누르면 닫힘은 원래 것 그대로) */
(function(){var sp=document.getElementById('splash');if(!sp||sp.querySelector('.ux-spw'))return;
  var H=[6,10,16,12,22,30,18,38,46,30,40,24,34,20,14,22,12,8],bars='<i class="d"></i><i class="d"></i><i class="d"></i>';
  H.forEach(function(h,k){bars+='<i style="--h:'+h+'px;--k:'+k+'"></i>'});bars+='<i class="d"></i><i class="d"></i><i class="d"></i>';
  var w=document.createElement('div');w.className='ux-spw';w.setAttribute('aria-hidden','true');
  w.innerHTML='<div class="ux-ring"><i></i><i></i><i></i><b><svg viewBox="0 0 24 24"><path d="M4 15v-3a8 8 0 0116 0v3"/><path d="M4 15a2 2 0 012-2h1v6H6a2 2 0 01-2-2z"/><path d="M20 15a2 2 0 00-2-2h-1v6h1a2 2 0 002-2z"/></svg></b></div>'+
    '<div class="ux-bars">'+bars+'</div><div class="ux-pill"><img src="'+LOGO+'" alt=""></div><div class="ux-tag">SOUNDSCAPE APP</div><p class="ux-sub">소리로 쉬고, 정보로 안심하는 여행</p>';
  sp.classList.add('ux-sp');sp.appendChild(w);sp.setAttribute('aria-label','신양애소리. 소리로 쉬고, 정보로 안심하는 여행')})();
function $(i){return document.getElementById(i)}
function q(s,r){return (r||document).querySelector(s)}
function qa(s,r){return [].slice.call((r||document).querySelectorAll(s))}
var IC={
 home:'<svg viewBox="0 0 24 24"><path d="M4 11l8-7 8 7"/><path d="M6 10v9h12v-9"/></svg>',
 map:'<svg viewBox="0 0 24 24"><path d="M3 9c2-2 4-2 6 0s4 2 6 0 4-2 6 0"/><path d="M3 15c2-2 4-2 6 0s4 2 6 0 4-2 6 0"/></svg>',
 ferry:'<svg viewBox="0 0 24 24"><path d="M4 14h16l-2 5H6z"/><path d="M7 14V9h10v5"/><path d="M12 9V5"/></svg>',
 places:'<svg viewBox="0 0 24 24"><path d="M12 21s7-6.2 7-11a7 7 0 10-14 0c0 4.800 7 11 7 11z"/><circle cx="12" cy="10" r="2.500"/></svg>',
 info:'<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M12 11v6"/><path d="M12 7.500v.010"/></svg>',
 ask:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12a8 8 0 01-11.600 7.100L4 20l1-4.600A8 8 0 1121 12z"/></svg>'};
var NAME={home:'홈',map:'소리 지도',ferry:'배 운항',places:'관광지',info:'안내'};

/* 愛를 빨간색으로 */
function red(root){
  if(!root)return;
  var w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT,null),n,L=[];
  while((n=w.nextNode())){var p=n.parentNode;if(!p||/^(SCRIPT|STYLE|TITLE|TEXTAREA|INPUT)$/.test(p.nodeName))continue;if(p.className==='ux-ae')continue;if(n.nodeValue.indexOf('愛')>=0)L.push(n)}
  L.forEach(function(n){var parts=n.nodeValue.split('愛'),f=document.createDocumentFragment();
    parts.forEach(function(t,i){if(i){var s=document.createElement('span');s.className='ux-ae';s.textContent='愛';f.appendChild(s)}if(t)f.appendChild(document.createTextNode(t))});
    n.parentNode.replaceChild(f,n)});
}

/* 설명을 "자세히"로 접기 */
function more(els,label){
  els=els.filter(function(e){return e&&e.parentNode&&!(e.parentNode.classList&&e.parentNode.classList.contains('ux-more'))});
  if(!els.length)return null;
  var d=document.createElement('details');d.className='ux-more';
  var s=document.createElement('summary');s.textContent=label||'자세히';d.appendChild(s);
  els[0].parentNode.insertBefore(d,els[0]);els.forEach(function(e){d.appendChild(e)});return d;
}

function bar(){
  var app=q('.app');if(!app||$('uxBar'))return;
  var b=document.createElement('div');b.id='uxBar';
  b.innerHTML='<button type="button" class="ux-brand" aria-label="신양애소리 홈으로">'+LOGOH+'</button><button type="button" id="uxAsk">'+IC.ask+'물어보기</button>';
  app.insertBefore(b,app.firstChild);
  q('.ux-brand',b).onclick=function(){if(location.hash&&location.hash!=='#home')location.hash='home';else window.scrollTo(0,0)};
  $('uxAsk').onclick=function(){var f=$('sybot-fab');if(f)f.click()};
}

function nav(){
  var n=q('.bottom-nav');if(!n||q('[data-menu="home"]',n))return;
  qa('button',n).forEach(function(b){var m=b.dataset.menu;if(!NAME[m])return;b.innerHTML='<span class="menu-icon">'+IC[m]+'</span><b>'+NAME[m]+'</b>'});
  var h=document.createElement('button');h.type='button';h.dataset.menu='home';h.innerHTML='<span class="menu-icon">'+IC.home+'</span><b>'+NAME.home+'</b>';
  h.onclick=function(){if(location.hash&&location.hash!=='#home')location.hash='home';else window.scrollTo(0,0)};
  n.insertBefore(h,n.firstChild);
  var ot=window.__tab;
  window.__tab=function(v){if(ot)ot(v);sync()};
}
function cur(){var b=q('.bottom-nav button[aria-current="page"]');return b?b.dataset.menu:'home'}
function sync(){
  var c=cur(),h=q('.bottom-nav [data-menu="home"]');
  if(!q('.bottom-nav button[aria-current="page"]')&&h)h.setAttribute('aria-current','page');
  document.body.dataset.ux=c;document.body.classList.remove('ux-pdetail');
  var vt=q('#view-map>.vt');if(vt)vt.textContent=c==='places'?'관광지':'소리 지도';
  var hp=$('places');if(hp)hp.textContent=c==='places'?'어디로 갈까요?':hp.textContent;
  if(c==='places')setTimeout(function(){window.scrollTo(0,0)},0);
}

/* 홈 */
function home(){
  var c=$('sxNow');
  if(c){
    var ms=qa(':scope>.sx-m',c);
    if(ms.length&&!q('.ux-meters',c)){var g=document.createElement('div');g.className='ux-meters';c.insertBefore(g,ms[0]);ms.forEach(function(m){g.appendChild(m)});
      qa('.sx-m small',g).forEach(function(s){var t=s.textContent.split(' · ')[0];if(t!==s.textContent)s.textContent=t})}
    /* 거친 날의 빨간 주의 문구(style 있는 것)는 접지 않고 그대로 보여 준다 */
    var slot=q(':scope>.sx-slot',c),note=qa(':scope>.sx-note',c).filter(function(n){return !n.getAttribute('style')})[0];
    more([slot,note].filter(Boolean),'이 정보는 어떻게 만드나요?');
  }
}

/* 소리 지도 · 관광지 */
function mapv(){
  var v=$('view-map');if(!v)return;
  var ss=qa(':scope>section',v);if(ss[0])ss[0].classList.add('ux-picksec');if(ss[1])ss[1].classList.add('ux-listsec');
  var pl=$('plist'),lg=q(':scope>.lg',v);
  if(pl&&lg&&!$('uxChips')){var ch=document.createElement('div');ch.id='uxChips';ch.setAttribute('aria-label','장소 고르기');lg.parentNode.insertBefore(ch,lg.nextSibling);
    ch.addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;var t=q('#plist button[data-i="'+b.dataset.i+'"]');if(t)t.click()})}
  if(pl&&!pl.__ux){pl.__ux=1;pl.addEventListener('click',function(e){if(e.target.closest('button')&&document.body.dataset.ux==='places'){document.body.classList.add('ux-pdetail');setTimeout(function(){window.scrollTo(0,0)},0)}})}
  var tl=$('toList');if(tl&&!tl.__ux){tl.__ux=1;tl.addEventListener('click',function(){document.body.classList.remove('ux-pdetail');setTimeout(function(){window.scrollTo(0,0)},0)})}
  chips();pick();
  if(ss[1])more(qa(':scope>.hint',ss[1]),'위치와 자료 출처');
  if(window.MutationObserver){
    if(pl)new MutationObserver(chips).observe(pl,{childList:true});
    var pk=$('pick');if(pk)new MutationObserver(function(){setTimeout(pick,0)}).observe(pk,{childList:true});
  }
}
function chips(){
  var ch=$('uxChips');if(!ch)return;
  ch.innerHTML=qa('#plist button').map(function(b){var i=q('i',b),s=q('span',b);return '<button type="button" data-i="'+b.dataset.i+'" aria-pressed="'+b.getAttribute('aria-pressed')+'"><i style="'+(i?i.getAttribute('style'):'')+'">'+(i?i.textContent:'')+'</i>'+(s?s.textContent:'')+'</button>'}).join('');
  var on=q('button[aria-pressed="true"]',ch);if(on&&ch.scrollWidth>ch.clientWidth)ch.scrollLeft=Math.max(0,on.offsetLeft-ch.clientWidth/2+on.offsetWidth/2);
}
function pick(){
  var pk=$('pick');if(!pk)return;
  var slot=q('.sx .sx-slot small',pk);if(slot&&!slot.__ux){slot.__ux=1;slot.textContent='아직 녹음이 없습니다.'}
  var ts=qa('.px .px-t',pk),src=q('.px .px-src',pk);
  var rest=ts.slice(1);if(src)rest.push(src);
  if(rest.length)more(rest,'설명 더 보기');
  var ln=$('sx-listen-note');if(ln&&!ln.__ux){ln.__ux=1;ln.textContent='컴퓨터로 만든 예시 소리입니다. 현장 녹음이 아닙니다.'}
}

/* 배 운항 */
function ferry(){
  var v=$('view-ferry');if(!v||$('uxJump'))return;
  var vt=q('.vt',v);if(vt)vt.textContent='배 운항';
  var secs=qa(':scope>section',v),fold=[];
  secs.forEach(function(s){if(q('#scatter,#months,#strip,#acc,ol.how',s))fold.push(s)});
  var notice=q(':scope>.notice',v),how=fold.filter(function(s){return q('ol.how',s)})[0];
  if(notice&&how)how.appendChild(notice);
  fold.forEach(function(s){var h=q(':scope>h2',s);if(!h)return;s.classList.add('ux-fold');h.setAttribute('role','button');h.tabIndex=0;h.setAttribute('aria-expanded','false');
    function t(){var o=s.classList.toggle('open');h.setAttribute('aria-expanded',String(o));if(o)window.dispatchEvent(new Event('resize'))}
    h.addEventListener('click',t);h.addEventListener('keydown',function(e){if(e.key==='Enter'||e.key===' '){e.preventDefault();t()}})});
  var live=$('livehead')?$('livehead').parentNode:null;
  if(live&&fold[0])fold[0].parentNode.insertBefore(live,fold[0]);
  var grp=null;
  if(fold[0]){grp=document.createElement('p');grp.className='ux-group';grp.id='uxPast';grp.textContent='지난 기록과 계산 방법 (눌러서 펼치기)';fold[0].parentNode.insertBefore(grp,fold[0])}
  ['seanote','fcnote','livenote','accnote'].forEach(function(id){var e=$(id);if(e)more([e],'자세히')});
  var T=[['오늘 운항',$('nowsec')],['결항 확률',$('ships')],['지금 바다',$('seanow')],['예보',$('fcsec')],['편별 상황',live],['지난 기록',grp]].filter(function(x){return x[1]});
  var j=document.createElement('div');j.id='uxJump';j.setAttribute('role','navigation');j.setAttribute('aria-label','배 운항 바로가기');
  j.innerHTML=T.map(function(x,i){return '<button type="button" data-k="'+i+'">'+x[0]+'</button>'}).join('');
  var first=$('nowsec')||secs[0];var stale=q(':scope>.live-stale',v);
  v.insertBefore(j,stale||first);
  var lock=0;
  j.addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;var el=T[+b.dataset.k][1];
    lock=Date.now()+900;qa('button',j).forEach(function(x){x.classList.toggle('on',x===b)});b.scrollIntoView({block:'nearest',inline:'center'});
    var y=el.getBoundingClientRect().top+window.pageYOffset-56-j.offsetHeight-10;
    var calm=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;window.scrollTo({top:Math.max(0,y),behavior:calm?'auto':'smooth'})});
  var tick=0;addEventListener('scroll',function(){if(tick||v.hidden||Date.now()<lock)return;tick=1;requestAnimationFrame(function(){tick=0;var line=56+j.offsetHeight+24,k=0;
    T.forEach(function(x,i){if(x[1].getBoundingClientRect().top<=line)k=i});
    qa('button',j).forEach(function(b,i){b.classList.toggle('on',i===k);if(i===k&&j.scrollWidth>j.clientWidth)j.scrollLeft=Math.max(0,b.offsetLeft-j.clientWidth/2+b.offsetWidth/2)})})},{passive:true});
  var b0=q('button',j);if(b0)b0.classList.add('on');
}

/* 안내 */
function info(){
  var v=$('view-info');if(!v)return;
  qa('.info-card',v).forEach(function(c){var h=q('h3',c);if(h&&h.textContent==='메뉴 안내'){var dl=q('dl',c);if(dl)dl.innerHTML=
    '<dt>홈</dt><dd>지금 추자 소리와 오늘 배 운항을 한눈에 봅니다.</dd>'+
    '<dt>소리 지도</dt><dd>지도에서 장소를 골라 그곳의 소리를 봅니다.</dd>'+
    '<dt>배 운항</dt><dd>오늘 운항, 결항 확률, 바다 날씨와 예보를 봅니다.</dd>'+
    '<dt>관광지</dt><dd>관광지 21곳의 목록과 설명을 봅니다.</dd>'+
    '<dt>물어보기</dt><dd>위쪽 단추를 누르면 앱 안의 자료로 답하는 안내봇이 열립니다.</dd>'}});
  if(!q('.ux-ver',v)){var p=document.createElement('p');p.className='ux-ver';p.textContent='v1.8';v.appendChild(p)}
}

/* 지난 자료 안내 띠는 갱신 시각만 */
function stale(){qa('.live-stale').forEach(function(b){var t=b.textContent;if(/갱신$/.test(t))return;var m=t.match(/\d+월 \d+일 \d+:\d+/);if(m)b.textContent=m[0]+' 갱신'})}

function run(){
  bar();nav();home();mapv();ferry();info();sync();red(document.body);
  document.documentElement.classList.add('ux-on');
  stale();var ap=q('.app');if(ap&&window.MutationObserver)new MutationObserver(stale).observe(ap,{childList:true,subtree:true,characterData:true});
  var hm=$('view-home');
  if(hm&&window.MutationObserver){var t=0;new MutationObserver(function(){clearTimeout(t);t=setTimeout(home,30)}).observe(hm,{childList:true,subtree:true})}
  setTimeout(function(){red(document.body)},400);
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',function(){setTimeout(run,0)});else setTimeout(run,0);
})();
"""


# ── 초록 테마 (2026-12-02 이도양 "어플 전체의 색을 파랑색이 아닌 초록색 테마로") ──
# 화면 파일 안의 파란 계열 색(색상각 195~235°)을 같은 밝기의 초록(135°, 로고·시작 화면의 #3E8A4E 계열)으로 바꾼다.
# 바다 물결 그림의 청록(#0891b2 등, 190° 근처)과 보라·빨강 같은 의미 색은 그대로 둔다.
import re, colorsys
GREEN_HUE = 135 / 360

# 지도 바다(#cfe0fb)·해안선(#9db4d6)과 항구 표시점(#2054ae)은 바다·항구를 뜻하는 색이라 파랑으로 둔다.
KEEP = {'#cfe0fb', '#9db4d6', '#2054ae'}

def _green_hex(m):
    h = m.group(0)
    if h.lower() in KEEP:
        return h
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
    H, L, S = colorsys.rgb_to_hls(r, g, b)
    if not (195 / 360 <= H <= 235 / 360) or S < 0.25:
        return h
    S2 = S * (0.55 if L < 0.85 else 0.75)
    r, g, b = colorsys.hls_to_rgb(GREEN_HUE, L, S2)
    return '#%02x%02x%02x' % (round(r * 255), round(g * 255), round(b * 255))

def _green_rgba(m):
    r, g, b = int(m.group(1)), int(m.group(2)), int(m.group(3))
    new = _green_hex(re.match(r'.*', '#%02x%02x%02x' % (r, g, b)))
    return 'rgba(%d,%d,%d,' % (int(new[1:3], 16), int(new[3:5], 16), int(new[5:7], 16))

def greenify(html):
    # 그림 자료(base64) 안은 건드리지 않는다
    parts = re.split(r'(data:[a-z/+0-9.-]+;base64,[A-Za-z0-9+/=]+)', html)
    for i in range(0, len(parts), 2):
        t = re.sub(r'#[0-9a-fA-F]{6}\b', _green_hex, parts[i])
        t = re.sub(r'rgba\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*,', _green_rgba, t)
        parts[i] = t
    return ''.join(parts)


def apply(html: str) -> str:
    if 'id="ux-css"' in html:
        return html
    add = '<style id="ux-css">' + CSS + '</style>\n<script id="ux-js">' + JS.replace('@@LOGO@@', LOGO) + '</script>\n'
    i = html.rfind('</body>')
    html = html[:i] + add + html[i:] if i >= 0 else html + add
    # 새 화면이 준비되기 전에 예전 배치가 잠깐 비치지 않게 가린다(2.5초 뒤에는 무조건 보임).
    pre = ('<style id="ux-pre">html:not(.ux-on) .app{visibility:hidden}</style>'
           '<script>setTimeout(function(){document.documentElement.classList.add("ux-on")},2500)</script>')
    j = html.find('<body>')
    html = html[:j + 6] + pre + html[j + 6:] if j >= 0 else pre + html
    return greenify(html)


if __name__ == '__main__':
    src, dst = sys.argv[1], sys.argv[2]
    open(dst, 'w', encoding='utf-8').write(apply(open(src, encoding='utf-8').read()))
    print('wrote', dst)
