# 2026-12-01 v1.3: three.js 바다 물결(도양님 요청). v1.4: 셀 애니메이션 느낌의 물결과 시작 화면에 떠다니는 'ㅊ ㅜ ㅈ ㅏ'. three.js r149(MIT)를 파일 안에 담아 오프라인에서도 돈다.
# 1) (v1.5에서 뺌) 시작 화면 물결·'ㅊ ㅜ ㅈ ㅏ'. 3) v1.5: 메인 파란 카드 아래 물결을 3D로
# 2) "지금 제주 앞바다"에 추자도 부이 실측 파고·풍속에 맞춰 높이와 속도가 바뀌는 물결
# 가볍게: 격자 96x40, 화소 배율 최대 1.5, 화면 밖이거나 앱이 뒤로 가면 멈춤. 움직임 줄이기 설정이면 한 장면만 그린다.
# WebGL이 안 되는 기기에서는 아무것도 넣지 않는다(기존 화면 그대로). 원래 자료·계산은 바꾸지 않는다.
import os
HERE=os.path.dirname(os.path.abspath(__file__))

CSS='''<style>
#sea3d{position:relative;margin:4px 0 12px;border-radius:16px;overflow:hidden;background:linear-gradient(#eaf2ff,#f7faff);height:150px}
#sea3d canvas{display:block;width:100%;height:100%}
#sea3d figcaption{position:absolute;left:12px;top:10px;right:12px;font-size:13px;font-weight:600;color:#1e3a8a;text-shadow:0 1px 0 rgba(255,255,255,.7);word-break:keep-all}
#view-home .top .hero3d{position:absolute;left:0;right:0;bottom:0;width:100%;height:150px;display:block;pointer-events:none}
#view-home .top>h1,#view-home .top>.now{position:relative;z-index:1}
</style>'''

JS=r'''<script>(function(){
if(!window.THREE)return;
var RM=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
function ok(){try{var c=document.createElement('canvas');return !!(c.getContext('webgl')||c.getContext('experimental-webgl'))}catch(e){return false}}
if(!ok())return;
var HF=function(x,y,t){return Math.sin(x*0.55+t*1.1)*0.55+Math.sin(x*0.23-y*0.41+t*0.7)*0.8+Math.sin(y*0.9+x*0.15+t*1.6)*0.25};
var VS='uniform float uT,uA,uS;varying float vH;varying vec2 vUv;varying vec2 vP;void main(){vUv=uv;vec3 p=position;float t=uT*uS;'+
 'float h=sin(p.x*0.55+t*1.1)*0.55+sin(p.x*0.23-p.y*0.41+t*0.7)*0.8+sin(p.y*0.9+p.x*0.15+t*1.6)*0.25;'+
 'p.z+=h*uA;vH=h;vP=p.xy;gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.0);}';
// 셀 애니메이션처럼 면을 3단으로 나누고, 물마루와 흰 물결 줄무늬를 얹는다(참고: 도양님이 보낸 핀터레스트 이미지의 느낌만 따름).
var FS='uniform vec3 uDeep,uLight,uFoam;uniform float uFade,uT,uS;varying float vH;varying vec2 vUv;varying vec2 vP;void main(){'+
 'float k=clamp(vH*0.32+0.5,0.0,1.0);float b=floor(k*3.0)/2.0;vec3 c=mix(uDeep,uLight,clamp(b,0.0,1.0));'+
 'float t=uT*uS;float s=sin(vP.y*2.4+sin(vP.x*0.35+t*0.6)*1.6-t*0.9);float line=smoothstep(0.93,0.985,s)*(0.55+0.45*k);'+
 'float crest=smoothstep(0.80,0.84,k);c=mix(c,uFoam,max(line,crest));'+
 'float a=mix(1.0,0.35,pow(vUv.y,1.6));a*=mix(1.0,smoothstep(0.0,0.3,vUv.y),uFade);gl_FragColor=vec4(c,a);}';
function jamo(ch){var cv=document.createElement('canvas');cv.width=cv.height=256;var g=cv.getContext('2d');
  g.font='800 200px "IBM Plex Sans KR","Apple SD Gothic Neo","Noto Sans KR","Malgun Gothic",sans-serif';g.textAlign='center';g.textBaseline='middle';
  g.lineJoin='round';g.lineWidth=30;g.strokeStyle=jamo.edge||'#0c4a6e';g.strokeText(ch,128,140);g.lineWidth=9;g.strokeStyle='#ffffff';g.strokeText(ch,128,140);g.fillStyle='#ffffff';g.fillText(ch,128,140);
  var tx=new THREE.CanvasTexture(cv);return new THREE.Sprite(new THREE.SpriteMaterial({map:tx,transparent:true,depthTest:false}))}
function sea(canvas,o){
  var r=new THREE.WebGLRenderer({canvas:canvas,antialias:true,alpha:true,powerPreference:'low-power'});
  r.setPixelRatio(Math.min(window.devicePixelRatio||1,1.5));
  var sc=new THREE.Scene(),cam=new THREE.PerspectiveCamera(38,1,0.1,100);var cp=o.cam||[0,-11,3.2];cam.position.set(cp[0],cp[1],cp[2]);var lk=o.look||[0,4,0];cam.lookAt(lk[0],lk[1],lk[2]);
  var u={uT:{value:0},uA:{value:o.amp},uS:{value:o.speed},uDeep:{value:new THREE.Color(o.deep)},uLight:{value:new THREE.Color(o.light)},uFoam:{value:new THREE.Color(o.foam||'#ffffff')},uFade:{value:o.fade||0}};
  var m=new THREE.Mesh(new THREE.PlaneGeometry(30,18,96,40),new THREE.ShaderMaterial({uniforms:u,vertexShader:VS,fragmentShader:FS,transparent:true,depthWrite:false}));
  m.position.y=3;sc.add(m);
  var L=[];jamo.edge=o.edge;if(o.letters)o.letters.split(' ').forEach(function(ch,i,a){var sp=jamo(ch),x=(i-(a.length-1)/2)*o.gap;sp.scale.set(o.size,o.size,1);sp.userData={x:x+(o.lx||0),y:o.ly,i:i};sc.add(sp);L.push(sp)});
  function place(){var t=u.uT.value*u.uS.value,rt=u.uT.value;L.forEach(function(sp){var d=sp.userData,h=HF(d.x,d.y,t)*u.uA.value,z=h+o.size*0.42,sx=1,sy=1,rot=Math.sin(t*0.9+d.i*1.7)*0.12;
    if(o.hop){// 귀여운 움직임: 한 글자씩 차례로 통 튀어 오르고, 내려앉을 때 살짝 납작해졌다 돌아온다
      var ph=((rt*0.42)+1-d.i*0.18)%1;
      if(ph<0.26){var q=ph/0.26;z+=Math.sin(q*Math.PI)*o.hop;sy=1+0.12*Math.sin(q*Math.PI);sx=1-0.06*Math.sin(q*Math.PI);rot+=Math.sin(q*Math.PI*2)*0.18}
      else if(ph<0.36){var w=(ph-0.26)/0.10;sy=1-0.16*Math.sin(w*Math.PI);sx=1+0.12*Math.sin(w*Math.PI);z-=0.08*Math.sin(w*Math.PI)}
      else{z+=Math.sin(rt*2.2+d.i)*0.04}}
    sp.position.set(d.x,d.y+3,z);sp.scale.set(o.size*sx,o.size*sy,1);sp.material.rotation=rot})}
  function size(){var w=canvas.clientWidth||300,h=canvas.clientHeight||150;r.setSize(w,h,false);cam.aspect=w/h;cam.updateProjectionMatrix()}
  size();var vis=true,run=false,t0=performance.now(),last=0;
  function frame(now){if(!canvas.isConnected){stop();return}
    if(!run)return;if(now-last>=33){last=now;u.uT.value=(now-t0)/1000;place();r.render(sc,cam)}requestAnimationFrame(frame)}
  function start(){if(RM){place();r.render(sc,cam);return}if(run||!vis||document.hidden)return;run=true;requestAnimationFrame(frame)}
  function stop(){run=false;if(!canvas.isConnected){m.geometry.dispose();m.material.dispose();L.forEach(function(sp){sp.material.map.dispose();sp.material.dispose()});r.dispose();try{r.forceContextLoss()}catch(e){}}}
  if('IntersectionObserver' in window)new IntersectionObserver(function(es){vis=es[0].isIntersecting;if(vis){size();start()}else run=false}).observe(canvas);
  document.addEventListener('visibilitychange',function(){document.hidden?run=false:start()});
  window.addEventListener('resize',function(){size();if(RM)r.render(sc,cam)});
  u.uT.value=1.3;place();r.render(sc,cam);start();
  return {set:function(a,s){u.uA.value=a;u.uS.value=s;if(RM)r.render(sc,cam)},resize:size};
}
window.__sea3d=sea;
// 1) 시작 화면
function splash(){var s=document.getElementById('splash');if(!s||s.querySelector('.sp-sea'))return;
  var c=document.createElement('canvas');c.className='sp-sea';c.setAttribute('aria-hidden','true');s.insertBefore(c,s.firstChild);
  try{sea(c,{amp:0.32,speed:0.9,deep:'#0891b2',light:'#67e8f9',fade:1,letters:'ㅊ ㅜ ㅈ ㅏ',gap:1.7,size:1.6,ly:-3.2})}catch(e){c.remove()}}
// v1.5: 도양님 요청으로 시작 화면은 원래대로(물결·글씨 없음). splash()는 쓰지 않는다.
// 3) 메인 화면 파란 카드 아래 물결: 기존 SVG(#heroWave)는 그대로 두고 숨긴 뒤 같은 자리에 3D 물결. 색은 카드의 파란 계열 유지.
function hero(){var top=document.querySelector('#view-home .top'),svg=document.getElementById('heroWave');if(!top||!svg||top.querySelector('.hero3d'))return;
  var c=document.createElement('canvas');c.className='hero3d';c.setAttribute('aria-hidden','true');top.appendChild(c);
  var B=window.__G&&window.__G.D.live.buoy,wh=B?Math.max(0.2,Math.min(4,B.wh)):1,ws=B?Math.max(0,Math.min(20,B.ws)):4;
  try{sea(c,{amp:0.12+wh*0.18,speed:0.55+ws*0.06,deep:'#4f74d8',light:'#8fa9e8',foam:'#dfe8fb',fade:0,cam:[0,-11,2.4],look:[0,4,2.2],letters:'ㅊ ㅜ ㅈ ㅏ',edge:'#1e3a8a',gap:1.3,size:1.3,ly:-5.5,lx:2.4,hop:0.55});svg.style.display='none'}catch(e){c.remove()}}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',hero);else hero();
// 2) 지금 제주 앞바다
function now(){var sec=document.getElementById('seanow');if(!sec||document.getElementById('sea3d'))return;
  var B=window.__G&&window.__G.D.live.buoy;
  var f=document.createElement('figure');f.id='sea3d';f.setAttribute('role','img');
  var cap=B?'추자도 부이 실측 파고 '+B.wh.toFixed(1)+' m · 바람 '+B.ws.toFixed(1)+' m/s에 맞춘 물결':'관측값을 받지 못해 보통 바다로 그린 물결';
  f.setAttribute('aria-label',cap);f.innerHTML='<canvas></canvas><figcaption>'+cap+'</figcaption>';
  var h2=sec.querySelector('h2');h2.parentNode.insertBefore(f,h2.nextSibling);
  var wh=B?Math.max(0.2,Math.min(4,B.wh)):1,ws=B?Math.max(0,Math.min(20,B.ws)):4;
  try{var S=sea(f.querySelector('canvas'),{amp:0.12+wh*0.22,speed:0.55+ws*0.06,deep:'#0891b2',light:'#67e8f9',fade:0});
    window.addEventListener('hashchange',function(){setTimeout(S.resize,50)})}catch(e){f.remove()}}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',now);else now();
})();</script>'''

def apply(t):
    lib=open(os.path.join(HERE,'vendor','three.r149.min.js'),encoding='utf-8').read()
    assert '</script' not in lib
    return t.rstrip()+'\n'+CSS+'\n<script>'+lib+'</script>\n'+JS+'\n'
