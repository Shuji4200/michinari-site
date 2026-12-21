
(()=>{
  const sky=(id,h,seed)=>{const s=document.getElementById(id);if(!s)return;let r=seed;const rnd=()=>(r=(r*9301+49297)%233280)/233280;let x=0,d='';
    while(x<1400){const w=30+rnd()*70,bh=40+rnd()*(h-90);d+=`<rect x="${x|0}" y="${(h-bh)|0}" width="${w|0}" height="${bh|0}"/>`;
      for(let k=h-bh+12;k<h-8;k+=16)d+=`<line x1="${(x+6)|0}" y1="${k|0}" x2="${(x+w-6)|0}" y2="${k|0}"/>`;x+=w+4+rnd()*16}
    d+=`<path d="M0 ${h-30} C 400 ${h-90}, 900 ${h-10}, 1400 ${h-70}"/><path d="M0 ${h-14} C 500 ${h-60}, 1000 ${h}, 1400 ${h-40}"/>`;
    s.innerHTML=d};
  sky('sky1',360,7);sky('sky2',260,21);
  /* 背景の街を線で描く：線を1本ずつ順番に引いていく（各0.5秒、少しずつずらして左から右へ） */
  const prep=svg=>{if(!svg)return;const els=[...svg.querySelectorAll('rect,line,path')],step=Math.min(.012,2.6/els.length);
    els.forEach((el,i)=>{let L;try{L=el.getTotalLength()}catch(_){L=0}
      if(!L&&el.tagName==='rect')L=2*(+el.getAttribute('width')+ +el.getAttribute('height'));
      if(!L&&el.tagName==='line')L=Math.hypot(el.getAttribute('x2')-el.getAttribute('x1'),el.getAttribute('y2')-el.getAttribute('y1'));
      L=Math.ceil(L)+1;el.style.transition='none';el.style.strokeDasharray=L;el.style.strokeDashoffset=L});
    svg.classList.add('draw');svg.getBoundingClientRect();
    els.forEach((el,i)=>{el.style.transition=`stroke-dashoffset .5s linear ${(i*step).toFixed(3)}s`})};
  const go=svg=>{if(!svg)return;svg.getBoundingClientRect();setTimeout(()=>requestAnimationFrame(()=>svg.classList.add('drawn')),150)};
  const s1=document.getElementById('city')||document.getElementById('sky1'),s2=document.getElementById('sky2'),fv=document.getElementById('fv');prep(s1);prep(s2);
  const start=()=>{go(s1);if(fv)setTimeout(()=>fv.classList.add('go'),150)};
  if(document.documentElement.classList.contains('splash-on'))document.addEventListener('splashend',start,{once:true});else start();
  if(s2){if('IntersectionObserver' in window){const o=new IntersectionObserver(es=>{if(es[0].isIntersecting){go(s2);o.disconnect()}},{rootMargin:'0px 0px -15% 0px'});o.observe(s2)}else go(s2)}
  const hd=document.getElementById('hd'),fx=document.getElementById('fx');let ly=0;
  addEventListener('scroll',()=>{const y=scrollY;hd.classList.toggle('hide',y>ly&&y>400&&!document.body.classList.contains('open'));ly=y;fx.classList.toggle('on',y>500)},{passive:true});
  document.getElementById('burger').addEventListener('click',()=>document.body.classList.toggle('open'));
  document.querySelectorAll('#drawer a').forEach(a=>a.addEventListener('click',()=>document.body.classList.remove('open')));
  document.querySelectorAll('.bar').forEach(b=>{const el=document.getElementById(b.dataset.for),s=b.querySelector('span');
    const u=()=>{const m=el.scrollWidth-el.clientWidth;const w=Math.min(100,Math.max(12,el.clientWidth/el.scrollWidth*100));s.style.width=w+'%';s.style.left=(m>0?el.scrollLeft/m*(100-w):0)+'%'};
    el.addEventListener('scroll',u,{passive:true});addEventListener('resize',u);u()});
  const els=document.querySelectorAll('.rv');
  if('IntersectionObserver' in window){const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('on');io.unobserve(e.target)}}),{rootMargin:'0px 0px -10% 0px'});els.forEach(e=>io.observe(e))}
  else els.forEach(e=>e.classList.add('on'));
})();

/* オープニング：1文字目の「m」を大きく出し、縮みながら残りの文字と図形が組み上がって、ロゴが完成したら幕が開く */
(()=>{
  const sp=document.getElementById('splash'),root=document.documentElement;if(!sp)return;
  const end=()=>{if(sp.classList.contains('done'))return;sp.classList.add('done');root.classList.remove('splash-on');document.dispatchEvent(new Event('splashend'));try{sessionStorage.setItem('mc_splash','1')}catch(_){}};
  if(!root.classList.contains('splash-on')){end();return}
  sp.addEventListener('click',end);
  const imgs=[...sp.querySelectorAll('.sp-logo img')],dots=[...sp.querySelectorAll('.sp-dot')];
  const at=(t,f)=>setTimeout(f,t);
  at(60,()=>sp.classList.add('s1'));
  at(750,()=>sp.classList.add('s2'));
  imgs.slice(1).forEach((im,i)=>{at(1000+i*85,()=>im.classList.add('on'))});
  dots.forEach((d,i)=>{at(950+i*85,()=>d.classList.add('on'));at(1300+i*85,()=>d.classList.add('out'))});
  at(1950,()=>sp.classList.add('s3'));
  at(2900,end);
})();

/* 計測：公式LINEボタンのクリックをGA4に送る（どこで押されたかも記録） */
document.addEventListener('click',e=>{
  const a=e.target.closest&&e.target.closest('a[href*="lin.ee"]');
  if(!a||typeof window.gtag!=='function')return;
  const loc=a.closest('.fx')?'fixed_bar':a.closest('.drawer')?'drawer':a.closest('.cta')?'cta':a.closest('.ph-hero,.hero,.fv')?'hero':a.closest('.ways')?'contact':a.closest('footer')?'footer':(location.pathname.indexOf('/thanks')>=0?'thanks':'body');
  gtag('event','line_click',{link_location:loc,page_path:location.pathname});
});
/* スマホ下の固定ボタン：最初の画面を過ぎたら出す */
(function(){var b=document.querySelector('.sbar');if(!b)return;var f=function(){b.classList.toggle('on',window.scrollY>window.innerHeight*0.6)};window.addEventListener('scroll',f,{passive:true});f()})();
