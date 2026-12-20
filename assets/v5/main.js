
(()=>{
  const sky=(id,h,seed)=>{const s=document.getElementById(id);if(!s)return;let r=seed;const rnd=()=>(r=(r*9301+49297)%233280)/233280;let x=0,d='';
    while(x<1400){const w=30+rnd()*70,bh=40+rnd()*(h-90);d+=`<rect x="${x|0}" y="${(h-bh)|0}" width="${w|0}" height="${bh|0}"/>`;
      for(let k=h-bh+12;k<h-8;k+=16)d+=`<line x1="${(x+6)|0}" y1="${k|0}" x2="${(x+w-6)|0}" y2="${k|0}"/>`;x+=w+4+rnd()*16}
    d+=`<path d="M0 ${h-30} C 400 ${h-90}, 900 ${h-10}, 1400 ${h-70}"/><path d="M0 ${h-14} C 500 ${h-60}, 1000 ${h}, 1400 ${h-40}"/>`;
    s.innerHTML=d};
  sky('sky1',360,7);sky('sky2',260,21);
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
