/* Shekalim is Yerushalmi printed with the Bavli. Sefaria keeps it under chapter.halacha.segment, in long segments; our pages
   use daf, amud and shorter segments. Every text request for "Shekalim.6a" (the text, Steinsaltz, and "Rashi", whose
   place קרבן העדה takes) is answered here from Sefaria's own segments, cut by yeru-shekalim.json. Loaded before app.js. */
(function(){
  var art=document.querySelector('article.daf[data-tractate="Shekalim"]'); if(!art) return;
  window.__RSH='קרבן העדה';
  var F=window.fetch.bind(window), SEF='https://www.sefaria.org/', API=SEF+'api/texts/', T='Jerusalem_Talmud_Shekalim', MAP=null, C={};
  var Q={g:['','?lang=he&context=0&commentary=0&vhe=William_Davidson_Edition_-_Hebrew'], s:['Steinsaltz_on_','?lang=he&context=0&pad=0'], k:['Korban_HaEdah_on_','?lang=he&context=0&pad=0']};
  function map(){ return MAP||(MAP=F('/yeru-shekalim.json').then(function(r){ if(!r.ok) throw r.status; return r.json(); }).catch(function(e){ MAP=null; throw e; })); }
  function hal(k,h){ var u=API+Q[k][0]+T+'.'+h+Q[k][1]; return C[u]||(C[u]=F(u).then(function(r){ if(!r.ok) throw r.status; return r.json(); }).then(function(j){ return j.he||[]; }).catch(function(e){ delete C[u]; throw e; })); }
  function dom(h){ return new DOMParser().parseFromString('<div>'+(h||'').replace(/<br\s*\/?>/gi,' ')+'</div>','text/html').body.firstChild; }
  function words(h,add){ var t=(add||'')+dom(h).textContent.replace(/\[דף [^\]]*\]/g,' '); return t.split(/\s+/).filter(Boolean); }
  function cut(h,a,b){   /* the html between two places of the plain text */
    var d=dom(h), r=document.createRange(), w=document.createTreeWalker(d,NodeFilter.SHOW_TEXT), p=0, n, L=d.textContent.length, s=null, e=null; a=Math.min(a,L); b=Math.min(b,L);
    while((n=w.nextNode())){ var q=p+n.nodeValue.length; if(!s&&a<=q){ s=[n,a-p]; } if(b<=q){ e=[n,b-p]; break; } p=q; }
    if(!s||!e) return ''; r.setStart(s[0],s[1]); r.setEnd(e[0],e[1]); var o=document.createElement('div'); o.appendChild(r.cloneContents()); return o.innerHTML.trim();
  }
  function amud(kind,am){ return map().then(function(m){ var L=m.seg[am]||[], hs={};
    L.forEach(function(x){ hs[x[0].split('.').slice(0,2).join('.')]=1; });
    return Promise.all(Object.keys(hs).map(function(h){ return hal(kind,h).then(function(v){ hs[h]=v; }); })).then(function(){
      return L.map(function(x){ var k=x[0].split('.'), v=hs[k[0]+'.'+k[1]][+k[2]-1];
        if(kind==='k') return x[5].map(function(i){ return (v||[])[i]; }).filter(Boolean);
        if(kind==='s') return cut(v,x[3],x[4]);
        return words(v,(m.add||{})[x[0]]).slice(x[1],x[2]).join(' '); }); }); }); }
  window.fetch=function(u,o){ var m=typeof u==='string'&&u.match(/\/api\/texts\/(Steinsaltz_on_|Rashi_on_)?Shekalim\.(\d+[ab])(?:\?|$)/); if(!m) return F(u,o);
    return amud(m[1]?(m[1][0]==='S'?'s':'k'):'g',m[2]).then(function(he){ return new Response(JSON.stringify({he:he,ref:'Shekalim '+m[2]}),{status:200,headers:{'Content-Type':'application/json'}}); }); };
  /* links that leave for Sefaria: our daf -> its chapter and halacha */
  document.addEventListener('click',function(e){ var a=e.target.closest&&e.target.closest('a[href*="sefaria.org/Shekalim."]'); if(!a||a.dataset.yr) return;
    var m=a.href.match(/Shekalim\.(\d+[ab])(?:\.(\d+))?/); if(!m) return; e.preventDefault(); e.stopPropagation();
    var go=function(h){ window.open(SEF+T+'.'+h+'?lang=he'+(/with=/.test(a.href)?'&with=Steinsaltz':''),'_blank','noopener'); };
    map().then(function(j){ var x=m[2]&&j.seg[m[1]]&&j.seg[m[1]][+m[2]-1]; go(x?x[0]:j.first[m[1]]||'1.1'); },function(){ go('1.1'); }); },true);
})();
