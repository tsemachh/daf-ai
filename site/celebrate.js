/* Celebrations (owner, 2026-12-30): fireworks — window.dafFireworks(ms) — used when a learner finishes a masechet
   (progress.js loads this file then), and page 1,000: a thank-you card with a share button on the home page and on the
   page itself, with fireworks once per visitor. The card shows only once the site holds data/milestone.json "n" pages,
   until its "until" date. Preview before that: ?mil in the address. */
(function(){
  /* fireworks: one canvas above the page that never blocks a tap, and is removed when the show ends */
  var busy=false;
  function show(ms){
    if(busy||(window.matchMedia&&matchMedia('(prefers-reduced-motion:reduce)').matches)) return; busy=true;
    var cv=document.createElement('canvas'), g=cv.getContext('2d'), r=Math.min(2,window.devicePixelRatio||1), W=innerWidth, H=innerHeight;
    cv.width=W*r; cv.height=H*r; g.scale(r,r); cv.className='mil-fw'; cv.setAttribute('aria-hidden','true'); document.body.append(cv);
    var COL=['#F2B632','#E4572E','#3E8EDE','#3BA776','#B65FCF','#F27BA5'], P=[], t0=performance.now(), last=t0, next=0, cnt=W<600?46:80;
    function burst(x,y){ var a=COL[Math.random()*6|0], b=COL[Math.random()*6|0], pw=(W<600?125:190)*(0.8+Math.random()*0.5);
      for(var i=0;i<cnt;i++){ var an=6.283*i/cnt, s=pw*(i%3?1:0.55)*(0.9+Math.random()*0.2); P.push({x:x,y:y,vx:Math.cos(an)*s,vy:Math.sin(an)*s,l:1,c:i%3?a:b}); } }
    (function step(now){
      var t=now-t0, dt=Math.min(0.04,(now-last)/1000); last=now;
      if(t<ms&&t>=next){ burst(W*(0.15+Math.random()*0.7),H*(0.12+Math.random()*0.4)); next=t+260+Math.random()*260; }
      g.clearRect(0,0,W,H); g.lineCap='round'; g.lineWidth=2.4;
      P=P.filter(function(p){ p.l-=dt/1.5; if(p.l<=0) return false; var k=Math.pow(0.22,dt); p.vx*=k; p.vy=p.vy*k+70*dt; p.x+=p.vx*dt; p.y+=p.vy*dt;
        g.globalAlpha=Math.min(1,p.l*1.6); g.strokeStyle=p.c; g.beginPath(); g.moveTo(p.x,p.y); g.lineTo(p.x-p.vx*0.07,p.y-p.vy*0.07); g.stroke(); return true; });
      if(t<ms||P.length) requestAnimationFrame(step); else { cv.remove(); busy=false; }
    })(t0);
  }
  window.dafFireworks=show;
})();
(function(){
  var D; try{D=JSON.parse(document.getElementById('milestone').textContent)}catch(e){return}
  if(!D.on&&!/[?&]mil\b/.test(location.search)) return;
  var N=D.n.toLocaleString('en-US'), K='mil-'+D.n, art=document.querySelector('article.daf'), ls=function(k,v){try{return v===undefined?localStorage.getItem(k):localStorage.setItem(k,v)}catch(e){return null}};
  function el(t,c,x){var e=document.createElement(t); if(c) e.className=c; if(x!=null) e.textContent=x; return e}
  var host=art?art.querySelector('header'):document.querySelector('.home-h'); if(!host||(!art&&ls(K+'-x')&&!/[?&]mil\b/.test(location.search))) return;
  var c=el('section','mil'); c.setAttribute('aria-label',N+' דפים באתר');
  c.append(el('b','mil-n',N), el('b','mil-h',art?'זה הדף ה־'+N+' באתר!':N+' דפים באתר!'));
  c.append(el('p',null,'תודה לכל מי שלומד כאן, שואל, מעיר ומתקן. '+(art?'מכירים מישהו שילמד מהדף הזה? שלחו לו אותו.':'מכירים מישהו שלומד דף יומי? שלחו לו את האתר.')));
  var row=el('div','mil-b'), sh=el('button','btn mil-s',art?'📤 שתפו את הדף':'📤 שתפו את האתר'); sh.type='button';
  sh.onclick=function(){ var u=location.origin+location.pathname+'?s=share',
      t=art?'🎆 '+D.he+' — הדף ה־'+N+' באתר ״דף צמח״! הסבר סוגיה אחר סוגיה ושאלות חזרה, בחינם:'
           :'🎆 '+N+' דפים באתר ״דף צמח״! דפי לימוד וחזרה לדף היומי, סוגיה אחר סוגיה, בחינם:';
    if(navigator.share) navigator.share({title:'דף צמח',text:t,url:u}).catch(function(){}); else window.open('https://wa.me/?text='+encodeURIComponent(t+' '+u),'_blank','noopener'); };
  row.append(sh);
  if(!art&&D.live){ var a=el('a','btn','לדף ה־'+N+' ←'); a.href='/'+D.page+'/'; row.append(a); }
  var calm=window.matchMedia&&matchMedia('(prefers-reduced-motion:reduce)').matches;
  if(!calm){ var again=el('button','btn','🎆 עוד זיקוקים'); again.type='button'; again.onclick=function(){dafFireworks(3500)}; row.append(again); }
  c.append(row);
  if(!art){ var x=el('button','mil-x','✕'); x.type='button'; x.setAttribute('aria-label','סגירה'); x.onclick=function(){ls(K+'-x','1'); c.remove()}; c.append(x); }
  host.after(c);
  if(!calm&&(!ls(K)||/[?&]mil\b/.test(location.search))){
    var go=function(){ if(document.hidden) return; document.removeEventListener('visibilitychange',go); ls(K,'1'); dafFireworks(4500); };
    document.addEventListener('visibilitychange',go); setTimeout(go,500);
  }
})();
