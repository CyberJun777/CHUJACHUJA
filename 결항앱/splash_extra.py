# 시작 화면(스플래시). 2026-11-30 도양님 요청. 참고: 낱말이 점을 밀며 나오는 로고 모션 영상.
# 흰 배경 + 파란 글자. 파란 점이 "파도", "바람", "뱃길"을 한 줄씩 밀어 내고, 낱말은 사라지지 않고 남는다.
# 마지막 줄에 "신양愛소리"가 나오고 점이 그 끝에 머문다. (2026-12-01 도양님: 낱말 유지, 1.3배 빠르게)
# 스크립트가 요소를 만들어 붙이므로, 스크립트가 돌지 않으면 스플래시도 없다(화면을 가린 채 멈추지 않는다).
# 열거나 새로 고칠 때마다 보인다(2026-12-01 도양님 "아예 안 뜬다": 한 번만 보이게 한 것이 원인이라 바꿈).
# 자료 갱신으로 저절로 다시 열릴 때만 건너뛴다(sinyang.skipSplash). 누르면 바로 닫힌다. 전체 약 2.6초.
CSS='''
/* Splash: a dot writes three words of the island, line by line, then the app name. The words stay. */
#splash{position:fixed;inset:0;z-index:9999;background:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;overflow:hidden;cursor:pointer;-webkit-tap-highlight-color:transparent}
#splash .sp-stack{display:flex;flex-direction:column;align-items:flex-start;font-size:clamp(36px,11.5vw,54px);font-weight:800;letter-spacing:-.04em;line-height:1.28}
#splash .sp-row{display:flex;align-items:center;height:1.28em;color:var(--c)}
#splash .sp-clip{display:block;overflow:hidden;width:0;white-space:nowrap;transition:width .25s cubic-bezier(.16,1,.3,1)}
#splash .sp-word{display:inline-block;padding-right:.16em}
#splash .sp-dot{flex:none;width:.6em;height:.6em;border-radius:50%;background:var(--c);transform:scale(0);transition:transform .23s cubic-bezier(.16,1,.3,1)}
#splash .sp-dot.on{transform:scale(1)}
#splash .sp-sub{margin:.5em 0 0;color:#33415c;font-size:16px;font-weight:500;letter-spacing:-.01em;line-height:1.5;white-space:nowrap;opacity:0;transform:translateY(6px);transition:opacity .3s cubic-bezier(.16,1,.3,1),transform .3s cubic-bezier(.16,1,.3,1)}
#splash .sp-sub.on{opacity:1;transform:none}
#splash.out{opacity:0;transition:opacity .3s cubic-bezier(.16,1,.3,1);pointer-events:none}
@media (max-width:339px){#splash .sp-sub{font-size:14px}}
@media (prefers-reduced-motion:reduce){#splash *,#splash.out{transition:none!important}}
'''
JS='''
(function(){
  // 열거나 새로 고칠 때마다 보여 준다. 새 자료를 받고 화면을 저절로 다시 열 때만, 다시 열기 직전에
  // sessionStorage 'sinyang.skipSplash'를 '1'로 두면 그 한 번은 건너뛴다(live-update.js가 쓴다).
  try{if(sessionStorage.getItem('sinyang.skipSplash')){sessionStorage.removeItem('sinyang.skipSplash');return}}catch(e){}
  if(!document.body||document.getElementById('splash'))return;
  var NAME='신양愛소리',ROWS=[['파도','#3B82F6'],['바람','#2563EB'],['뱃길','#1E3A8A'],[NAME,'#1D4FD7']];
  var s=document.createElement('div');s.id='splash';s.setAttribute('role','img');s.setAttribute('aria-label','파도, 바람, 뱃길. '+NAME+', 추자도 신양2리의 바다 소리와 뱃길');
  s.innerHTML='<div class="sp-stack" aria-hidden="true">'+ROWS.map(function(r){return '<div class="sp-row" style="--c:'+r[1]+'"><span class="sp-clip"><span class="sp-word">'+r[0]+'</span></span></div>'}).join('')+'<p class="sp-sub">추자도 신양2리의 바다 소리와 뱃길</p></div>';
  document.body.appendChild(s);
  var stack=s.querySelector('.sp-stack'),rows=[].slice.call(s.querySelectorAll('.sp-row')),sub=s.querySelector('.sp-sub');
  var dot=document.createElement('span');dot.className='sp-dot';rows[0].appendChild(dot);
  var opened=[],gone=false,timers=[];
  // 낱말이 열리는 동안 덩어리가 좌우로 흔들리지 않게, 가장 긴 줄 폭으로 미리 잡아 둔다
  function size(){var w=0;rows.forEach(function(r){w=Math.max(w,r.querySelector('.sp-word').offsetWidth)});stack.style.width=Math.ceil(Math.max(w+dot.offsetWidth,sub.offsetWidth))+'px';
    opened.forEach(function(i){rows[i].querySelector('.sp-clip').style.width=rows[i].querySelector('.sp-word').offsetWidth+'px'})}
  function later(f,ms){timers.push(setTimeout(function(){if(!gone)f()},ms))}
  function close(){if(gone)return;gone=true;timers.forEach(clearTimeout);s.classList.add('out');setTimeout(function(){if(s.parentNode)s.parentNode.removeChild(s)},320)}
  function open(i){rows[i].appendChild(dot);opened.push(i);var c=rows[i].querySelector('.sp-clip');c.offsetWidth;c.style.width=rows[i].querySelector('.sp-word').offsetWidth+'px'}
  s.addEventListener('click',close);size();
  var calm=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
  if(calm){dot.classList.add('on');rows.forEach(function(_,i){open(i)});sub.classList.add('on');later(close,1400);return}
  var t=50;later(function(){dot.classList.add('on')},t);t+=250;
  rows.forEach(function(_,i){later(function(){open(i)},t);t+=i<rows.length-1?420:220});
  later(function(){sub.classList.add('on')},t);t+=800;later(close,t);
  if(document.fonts&&document.fonts.ready)document.fonts.ready.then(function(){if(!gone)size()});
})();
'''
def apply(t):
    blk='<style id="sp-css">'+CSS+'</style>\n<script id="sp-js">'+JS+'</script>\n'
    i=t.rindex('</body>') if '</body>' in t else len(t)
    return t[:i]+blk+t[i:]
