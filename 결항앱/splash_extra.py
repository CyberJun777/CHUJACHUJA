# 시작 화면(스플래시). 2026-11-30 도양님 요청. 흰 배경 + 파란 물결, 앱 이름 신양愛소리.
# 스크립트가 요소를 만들어 붙이므로, 스크립트가 돌지 않으면 스플래시도 없다(화면을 가린 채 멈추지 않는다).
# 한 번 연 동안(sessionStorage)에는 한 번만 보이고, 누르면 바로 닫힌다. 물결 높이는 부이 실측 파고를 쓴다.
CSS='''
/* Splash: white ground, the village name, and the sea rising from below. */
#splash{position:fixed;inset:0;z-index:9999;background:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;overflow:hidden;cursor:pointer;-webkit-tap-highlight-color:transparent}
#splash .sp-in{position:relative;z-index:1;text-align:center;padding:0 28px;margin-top:-18vh}
#splash h1{margin:0;color:var(--hero,#1D4FD7);font-size:clamp(40px,12.5vw,58px);font-weight:800;letter-spacing:-.04em;line-height:1.15}
#splash p{margin:14px 0 0;color:#33415c;font-size:16px;font-weight:500;letter-spacing:-.01em;line-height:1.5;word-break:keep-all}
#splash svg{position:absolute;left:0;bottom:0;width:200%;height:46vh;display:block}
#splash .sp-sea{position:absolute;left:0;right:0;bottom:0;height:46vh}
#splash.out{opacity:0;transform:translateY(-14px);transition:opacity .45s cubic-bezier(.16,1,.3,1),transform .45s cubic-bezier(.16,1,.3,1);pointer-events:none}
@media (prefers-reduced-motion:no-preference){
  #splash .sp-in{animation:sp-name .9s cubic-bezier(.16,1,.3,1) both}
  #splash .sp-sea{animation:sp-rise 1.3s cubic-bezier(.16,1,.3,1) both}
  #splash svg.a{animation:sp-drift 9s linear infinite}
  #splash svg.b{animation:sp-drift 14s linear infinite}
  #splash svg.c{animation:sp-drift 20s linear infinite}
}
@keyframes sp-name{from{opacity:0;transform:translateY(10px)}}
@keyframes sp-rise{from{transform:translateY(60%)}}
@keyframes sp-drift{to{transform:translateX(-50%)}}
@media (prefers-reduced-motion:reduce){#splash.out{transition:none}}
'''
JS='''
(function(){
  try{if(sessionStorage.getItem('sinyang.splash'))return;sessionStorage.setItem('sinyang.splash','1')}catch(e){}
  if(!document.body||document.getElementById('splash'))return;
  var B=null;try{B=window.__G&&window.__G.D.live.buoy}catch(e){}
  var wh=B&&isFinite(B.wh)?B.wh:0.8,amp=Math.max(6,Math.min(34,wh*14));
  // 두 화면 폭만큼 그려서 반 폭씩 흘려보내면 이음매 없이 이어진다
  function wave(a,n,y,ph){var d='M0 300 L0 '+y;for(var x=0;x<=1600;x+=8)d+=' L'+x+' '+(y+a*Math.sin((x/800*n+ph)*6.2832)).toFixed(1);return d+' L1600 300Z'}
  function layer(cls,a,n,y,ph,fill){return '<svg class="'+cls+'" viewBox="0 0 1600 300" preserveAspectRatio="none" aria-hidden="true"><path d="'+wave(a,n,y,ph)+'" fill="'+fill+'"/></svg>'}
  var s=document.createElement('div');s.id='splash';s.setAttribute('role','img');s.setAttribute('aria-label','신양愛소리, 추자도 신양2리 사운드스케이프');
  s.innerHTML='<div class="sp-in"><h1>신양愛소리</h1><p>추자도 신양2리의 바다 소리와 뱃길</p></div>'+
    '<div class="sp-sea">'+layer('c',amp*.7,2,70,.1,'#CFE0FB')+layer('b',amp*.9,3,112,.45,'#6E97F0')+layer('a',amp,2,160,.8,'#1D4FD7')+'</div>';
  document.body.appendChild(s);
  var gone=false;function close(){if(gone)return;gone=true;s.classList.add('out');setTimeout(function(){if(s.parentNode)s.parentNode.removeChild(s)},500)}
  s.addEventListener('click',close);
  var calm=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
  setTimeout(close,calm?1200:2200);
})();
'''
def apply(t):
    blk='<style id="sp-css">'+CSS+'</style>\n<script id="sp-js">'+JS+'</script>\n'
    i=t.rindex('</body>') if '</body>' in t else len(t)
    return t[:i]+blk+t[i:]
