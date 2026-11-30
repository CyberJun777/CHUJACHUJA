# 시작 화면(스플래시). 2026-11-30 도양님 요청, 같은 날 밤 참고 영상(낱말이 점을 밀며 나왔다가 점으로 접히는 로고 모션)에 맞춰 다시 만듦.
# 흰 배경 + 파란 글자. 파란 점이 찍히고 "파도 → 바람 → 뱃길"이 차례로 점을 밀며 나왔다 접힌 뒤 "신양愛소리"가 남는다.
# 스크립트가 요소를 만들어 붙이므로, 스크립트가 돌지 않으면 스플래시도 없다(화면을 가린 채 멈추지 않는다).
# 한 번 연 동안(sessionStorage)에는 한 번만 보이고, 누르면 바로 닫힌다. 전체 약 4초.
CSS='''
/* Splash: one dot, words that push it aside and fold back into it, then the app name. */
#splash{position:fixed;inset:0;z-index:9999;background:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;overflow:hidden;cursor:pointer;-webkit-tap-highlight-color:transparent;--sp:#1D4FD7}
#splash .sp-row{display:flex;align-items:center;justify-content:center;height:1.3em;font-size:clamp(38px,12vw,56px);font-weight:800;letter-spacing:-.04em;line-height:1.3;color:var(--sp);transition:color .2s linear}
#splash .sp-clip{display:block;overflow:hidden;width:0;white-space:nowrap;transition:width .32s cubic-bezier(.16,1,.3,1)}
#splash .sp-clip.fold{transition:width .22s cubic-bezier(.7,0,.84,0)}
#splash .sp-word{display:inline-block;padding-right:.16em}
#splash .sp-dot{flex:none;width:.6em;height:.6em;border-radius:50%;background:var(--sp);transition:background-color .2s linear,transform .3s cubic-bezier(.16,1,.3,1);transform:scale(0)}
#splash .sp-dot.on{transform:scale(1)}
#splash .sp-sub{margin:16px 0 0;padding:0 28px;text-align:center;color:#33415c;font-size:16px;font-weight:500;letter-spacing:-.01em;line-height:1.5;word-break:keep-all;opacity:0;transform:translateY(6px);transition:opacity .4s cubic-bezier(.16,1,.3,1),transform .4s cubic-bezier(.16,1,.3,1)}
#splash .sp-sub.on{opacity:1;transform:none}
#splash.out{opacity:0;transition:opacity .4s cubic-bezier(.16,1,.3,1);pointer-events:none}
@media (prefers-reduced-motion:reduce){#splash *,#splash.out{transition:none!important}}
'''
JS='''
(function(){
  try{if(sessionStorage.getItem('sinyang.splash'))return;sessionStorage.setItem('sinyang.splash','1')}catch(e){}
  if(!document.body||document.getElementById('splash'))return;
  var NAME='신양愛소리',STEPS=[['파도','#1D4FD7'],['바람','#3B82F6'],['뱃길','#1E3A8A']],BRAND='#1D4FD7';
  var s=document.createElement('div');s.id='splash';s.setAttribute('role','img');s.setAttribute('aria-label',NAME+', 추자도 신양2리의 바다 소리와 뱃길');
  s.innerHTML='<div class="sp-row" aria-hidden="true"><span class="sp-clip"><span class="sp-word"></span></span><span class="sp-dot"></span></div><p class="sp-sub" aria-hidden="true">추자도 신양2리의 바다 소리와 뱃길</p>';
  document.body.appendChild(s);
  var clip=s.querySelector('.sp-clip'),word=s.querySelector('.sp-word'),dot=s.querySelector('.sp-dot'),sub=s.querySelector('.sp-sub');
  var gone=false,timers=[];
  function later(f,ms){timers.push(setTimeout(function(){if(!gone)f()},ms))}
  function close(){if(gone)return;gone=true;timers.forEach(clearTimeout);s.classList.add('out');setTimeout(function(){if(s.parentNode)s.parentNode.removeChild(s)},420)}
  s.addEventListener('click',close);
  function open(txt,col){word.textContent=txt;s.style.setProperty('--sp',col);clip.classList.remove('fold');clip.style.width=word.offsetWidth+'px'}
  function fold(){clip.classList.add('fold');clip.style.width='0px'}
  var calm=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
  if(calm){dot.classList.add('on');open(NAME,BRAND);sub.classList.add('on');later(close,1400);return}
  var t=60;later(function(){dot.classList.add('on')},t);t+=320;
  STEPS.forEach(function(st){later(function(){open(st[0],st[1])},t);t+=540;later(fold,t);t+=240});
  later(function(){open(NAME,BRAND)},t);t+=260;later(function(){sub.classList.add('on')},t);t+=650;later(close,t);
  // 글꼴이 늦게 오면 낱말 폭이 달라지므로 열려 있는 낱말의 폭을 다시 잰다
  if(document.fonts&&document.fonts.ready)document.fonts.ready.then(function(){if(!gone&&clip.style.width!=='0px'&&word.textContent)clip.style.width=word.offsetWidth+'px'});
})();
'''
def apply(t):
    blk='<style id="sp-css">'+CSS+'</style>\n<script id="sp-js">'+JS+'</script>\n'
    i=t.rindex('</body>') if '</body>' in t else len(t)
    return t[:i]+blk+t[i:]
