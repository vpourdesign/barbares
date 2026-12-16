(function(){
  const nav=document.querySelector('.nav');
  const menu=document.getElementById('menu');
  const ov=document.getElementById('bk-ov');
  const bk=document.getElementById('bk');
  let menuOpen=false,last=0;

  window.toggleMenu=function(){menuOpen=!menuOpen;menu.classList.toggle('open',menuOpen);document.body.style.overflow=menuOpen?'hidden':'';};
  window.openBooking=function(){if(menuOpen)toggleMenu();ov.classList.add('open');bk.classList.add('open');document.body.style.overflow='hidden';};
  window.closeBooking=function(){if(!ov||!bk)return;ov.classList.remove('open');bk.classList.remove('open');document.body.style.overflow=menuOpen?'hidden':'';};
  window.selectLocation=function(b){const u=b.getAttribute('data-url');if(u)window.open(u,'_blank','noopener,noreferrer');closeBooking();};

  window.addEventListener('scroll',()=>{const y=window.scrollY;nav.classList.toggle('scrolled',y>24);nav.classList.toggle('hidden',window.innerWidth>760&&y>300&&y>last&&!menuOpen);last=y;},{passive:true});
  document.addEventListener('keydown',e=>{if(e.key==='Escape'){if(menuOpen)toggleMenu();closeBooking();}});

  // ---- Motion : titres mot par mot, chiffres qui comptent (désactivé si « réduire les animations »)
  const motionOK=!window.matchMedia('(prefers-reduced-motion: reduce)').matches&&!location.search.includes('shot=1');
  if(motionOK){
    document.documentElement.classList.add('motion');
    const heads=document.querySelectorAll('main h1, .sec-head h2, .svc-head h2, .acad-title, .cta h2, .split .copy h2, .blk-t, .aside-t, .statement h2');
    heads.forEach(h=>{
      if(h.closest('.bk')||h.dataset.split)return; h.dataset.split=1;
      // le texte du titre va dans un bloc à part (les titres en grille gardent leur mise en page), la sous-ligne reste à côté
      const main=document.createElement('span');main.className='h-main';
      [...h.childNodes].forEach(n=>{if(n.nodeType===1&&n.classList.contains('hero-cities')){n.classList.add('w-fade');}else{main.appendChild(n);}});
      h.insertBefore(main,h.firstChild);
      let i=0;
      const walk=node=>{[...node.childNodes].forEach(n=>{
        if(n.nodeType===3){const frag=document.createDocumentFragment();n.textContent.split(/(\s+)/).forEach(p=>{if(!p)return;if(/^\s+$/.test(p)){frag.appendChild(document.createTextNode(' '));return;}const o=document.createElement('span');o.className='w';const inn=document.createElement('span');inn.textContent=p;inn.style.setProperty('--i',i++);o.appendChild(inn);frag.appendChild(o);});n.replaceWith(frag);}
        else if(n.nodeType===1&&n.tagName!=='BR'){const o=document.createElement('span');o.className='w';const inn=document.createElement('span');inn.style.setProperty('--i',i++);n.replaceWith(o);inn.appendChild(n);o.appendChild(inn);}
      });};
      walk(main);
      const sub=h.querySelector('.w-fade');if(sub)sub.style.setProperty('--i',i);
      h.classList.add('has-words');
      if(!h.closest('.rv,.rv-stagger'))h.classList.add('rv');
    });
    // tout repart de zéro pour que l'entrée se joue au chargement
    document.querySelectorAll('.rv.in').forEach(el=>el.classList.remove('in'));
    // chiffres qui comptent
    const fmt=n=>n.toLocaleString('fr-CA');
    const cio=new IntersectionObserver(es=>{es.forEach(e=>{if(!e.isIntersecting)return;cio.unobserve(e.target);const el=e.target;const m=el.textContent.match(/^(\d[\d\s\u00a0\u202f]*)(.*)$/);if(!m)return;const end=parseInt(m[1].replace(/\D/g,''),10);const rest=m[2];const t0=performance.now(),d=1400;
      const step=t=>{const k=Math.min(1,(t-t0)/d);const v=Math.round(end*(1-Math.pow(2,-10*k)));el.textContent=fmt(v)+rest;if(k<1)requestAnimationFrame(step);else el.textContent=m[0];};requestAnimationFrame(step);});},{threshold:.6});
    document.querySelectorAll('.ahero-stats dd, .acad-stats dd, .stat b, .pstats dd').forEach(el=>cio.observe(el));
  }

  const io=new IntersectionObserver(es=>{es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target);}});},{threshold:.12,rootMargin:'0px 0px -8% 0px'});
  document.querySelectorAll('.rv,.rv-stagger').forEach(el=>{if(location.search.includes('shot=1'))el.classList.add('in');else io.observe(el);});

  if(location.search.includes('shot=1')){const y=parseInt((location.search.match(/y=(\d+)/)||[0,0])[1]);const st=document.createElement('style');st.textContent='.hero{min-height:900px!important}.nav{position:absolute!important}';document.head.appendChild(st);if(y)document.body.style.marginTop=(-y)+'px';}
  // mark current nav link
  const here=location.pathname.replace(/\/$/,'')||'/';
  document.querySelectorAll('.nav-links a').forEach(a=>{const h=a.getAttribute('href');if(h&&!h.includes('#')&&h===here)a.setAttribute('aria-current','page');});

  // carte des services : la photo suit la rangée survolée ou ciblée au clavier
  document.querySelectorAll('.svc').forEach(svc=>{const ph=svc.querySelectorAll('.svc-ph');const show=i=>ph.forEach(x=>x.classList.toggle('on',x.dataset.i===i));svc.querySelectorAll('.svc-row').forEach(r=>{r.addEventListener('mouseenter',()=>show(r.dataset.i));r.addEventListener('focus',()=>show(r.dataset.i));});});

  // bouton flottant : visible après le héros, caché quand le formulaire est à l'écran
  const fc=document.querySelector('[data-float-cta]');
  if(fc){const hero=document.querySelector('.ahero,.hero,.phero');const form=document.getElementById('inscription');let pastHero=false,onForm=false;const upd=()=>fc.classList.toggle('on',pastHero&&!onForm);
    if(hero)new IntersectionObserver(es=>{pastHero=!es[0].isIntersecting;upd();}).observe(hero);
    if(form)new IntersectionObserver(es=>{onForm=es[0].isIntersecting;upd();},{threshold:.15}).observe(form);}

  // image fallback for stock photos
  document.querySelectorAll('img[data-fallback]').forEach(img=>{img.addEventListener('error',()=>{if(img.dataset.done)return;img.dataset.done=1;img.src=img.dataset.fallback;});});
})();

// Formulaires : horodatage anti-robot, page d'origine, envoi sans recharger (repli : envoi classique vers /merci)
(function(){
  document.querySelectorAll('form[data-lead]').forEach(f=>{
    const t0=Date.now(), t=f.querySelector('[name=t]');
    const pg=f.querySelector('[name=page]'); if(pg) pg.value=location.pathname+location.search;
    if(location.search.includes('erreur=1')){const m=f.querySelector('.form-msg');m.textContent="L'envoi n'a pas fonctionné. Vérifiez vos coordonnées ou appelez au 514 898-0758.";m.hidden=false;}
    f.addEventListener('submit',async e=>{
      if(t) t.value=Date.now()-t0;
      e.preventDefault(); location.href='/barbares/domaines/apercu/lusineacademiedebarbier.com/merci.html'; return;
      const b=f.querySelector('button[type=submit]'), msg=f.querySelector('.form-msg');
      b.disabled=true;
      try{
        const r=await fetch(f.action,{method:'POST',headers:{'Accept':'application/json'},body:new URLSearchParams(new FormData(f))});
        const d=await r.json().catch(()=>({}));
        if(r.ok&&d.ok){window.dataLayer=window.dataLayer||[];window.dataLayer.push({event:'generate_lead',form_id:f.id});location.href=d.redirect||'/merci';return;}
        msg.textContent=d.error||"L'envoi n'a pas fonctionné. Réessayez ou appelez au 514 898-0758.";msg.hidden=false;
      }catch(err){msg.textContent="L'envoi n'a pas fonctionné. Réessayez ou appelez au 514 898-0758.";msg.hidden=false;}
      b.disabled=false;
    });
  });
})();
