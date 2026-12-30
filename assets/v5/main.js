
(()=>{
  const sky=(id,h,seed)=>{const s=document.getElementById(id);if(!s)return;let r=seed;const rnd=()=>(r=(r*9301+49297)%233280)/233280;let x=0,d='';
    while(x<1400){const w=30+rnd()*70,bh=40+rnd()*(h-90);d+=`<rect x="${x|0}" y="${(h-bh)|0}" width="${w|0}" height="${bh|0}"/>`;
      for(let k=h-bh+12;k<h-8;k+=16)d+=`<line x1="${(x+6)|0}" y1="${k|0}" x2="${(x+w-6)|0}" y2="${k|0}"/>`;x+=w+4+rnd()*16}
    d+=`<path d="M0 ${h-30} C 400 ${h-90}, 900 ${h-10}, 1400 ${h-70}"/><path d="M0 ${h-14} C 500 ${h-60}, 1000 ${h}, 1400 ${h-40}"/>`;
    s.innerHTML=d};
  sky('sky1',360,7);sky('sky2',260,21);
  /* 背景の街を線で描く：線を1本ずつ順番に引いていく（各0.5秒、少しずつずらして左から右へ） */
  const prep=svg=>{if(!svg)return;const els=[...svg.querySelectorAll('rect,line,path')],step=Math.min(.012,2.6/els.length);
    // 長さを先に全部測ってから書き込む（測る→書くを交互にすると、そのたびに計算し直して重くなる）
    const len=els.map(el=>{const n=k=>+el.getAttribute(k)||0;
      if(el.tagName==='rect')return 2*(n('width')+n('height'));
      if(el.tagName==='line')return Math.hypot(n('x2')-n('x1'),n('y2')-n('y1'));
      try{return el.getTotalLength()}catch(_){return 0}});
    els.forEach((el,i)=>{const L=Math.ceil(len[i])+1;el.style.transition='none';el.style.strokeDasharray=L;el.style.strokeDashoffset=L});
    svg.classList.add('draw');svg.getBoundingClientRect();
    els.forEach((el,i)=>{el.style.transition=`stroke-dashoffset .5s linear ${(i*step).toFixed(3)}s`})};
  const go=svg=>{if(!svg)return;svg.getBoundingClientRect();setTimeout(()=>requestAnimationFrame(()=>svg.classList.add('drawn')),150)};
  const s1=document.getElementById('city')||document.getElementById('sky1'),s2=document.getElementById('sky2'),fv=document.getElementById('fv');prep(s1);prep(s2);
  const start=()=>{go(s1);if(fv)setTimeout(()=>fv.classList.add('go'),150)};
  if(document.documentElement.classList.contains('splash-on'))document.addEventListener('splashend',start,{once:true});else start();
  if(s2){if('IntersectionObserver' in window){const o=new IntersectionObserver(es=>{if(es[0].isIntersecting){go(s2);o.disconnect()}},{rootMargin:'0px 0px -15% 0px'});o.observe(s2)}else go(s2)}
  const hd=document.getElementById('hd'),fx=document.getElementById('fx');let ly=0;
  addEventListener('scroll',()=>{const y=scrollY;hd.classList.toggle('hide',y>ly&&y>400&&!document.body.classList.contains('open'));ly=y;fx.classList.toggle('on',y>500)},{passive:true});
  document.getElementById('burger').addEventListener('click',()=>{document.body.classList.toggle('open');dwGo('top')});
  // スマホのメニュー：大項目→中項目の切り替え
  function dwGo(id){const t=document.getElementById('dw-'+id),lv=t?+t.dataset.lv:0;document.querySelectorAll('#drawer .dw__p').forEach(p=>{const on=p.id==='dw-'+id;p.classList.toggle('is-on',on);p.classList.toggle('is-l',!on&&+p.dataset.lv<lv);p.setAttribute('aria-hidden',on?'false':'true');p.inert=!on;if(on)p.scrollTop=0});document.getElementById('drawer').classList.toggle('is-sub',id!=='top')}
  document.querySelectorAll('#drawer .dw__p').forEach(p=>{p.inert=p.getAttribute('aria-hidden')==='true'});
  document.querySelectorAll('#drawer [data-dw]').forEach(b=>b.addEventListener('click',()=>dwGo(b.dataset.dw)));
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

/* ---------- 計測（GA4）：どこで・何が押されたか ----------
   line_click   公式LINEボタン        link_location
   cta_click    無料相談・問い合わせへのボタン  link_location, link_text
   media_click  MARKETING ROADへのリンク  link_location, link_text
   select_content コラム・資料・サービスのカード  content_type, item_id, list_name, index
   column_tab   トップのコラムの人気／新着タブ  tab
   lang_switch  日本語／英語の切り替え  language
   form_start_contact お問い合わせフォームの入力開始  form_language
   doc_form_start     資料フォームの入力開始  doc_name（assets/v5/doc-form.js）
   read_progress コラムを読んだ深さ    percent（25/50/75/100）, item_id
*/
(function(){
  const send=(n,p)=>{if(typeof window.gtag==='function')gtag('event',n,p||{})};
  const where=a=>a.closest('.sbar,.fx')?'fixed_bar':a.closest('.drawer')?'drawer':a.closest('header,.hd')?'header':a.closest('.col-cta')?'column_end':a.closest('.mid-cta')?'column_mid':a.closest('.cta,#contact')?'cta':a.closest('.ph-hero,.hero,.fv')?'hero':a.closest('.free,.fs')?'free_start':a.closest('.ways')?'contact':a.closest('footer')?'footer':(location.pathname.indexOf('/thanks')>=0?'thanks':'body');
  const slug=h=>{const m=(h||'').match(/(?:^|\/)(column|document|service)\/([^\/#?]+)/);return m?[m[1],m[2]]:null};
  document.addEventListener('click',e=>{
    const a=e.target.closest&&e.target.closest('a,button');if(!a)return;
    const h=a.getAttribute('href')||'';
    if(/lin\.ee/.test(h)){send('line_click',{link_location:where(a)});return}
    if(/(?:^|\/)contact\/(index\.html)?(#.*)?$/.test(h)&&!a.closest('nav .gnav,.gnav')){send('cta_click',{link_location:where(a),link_text:(a.textContent||'').trim().slice(0,40)});return}
    if(/^https:\/\/markeroad\.com/.test(h)){send('media_click',{link_location:where(a),link_text:(a.textContent||'').trim().slice(0,40)});return}
    if(a.matches('.ctab button')){send('column_tab',{tab:a.dataset.t==='hsColP'?'popular':'new'});return}
    if(a.matches('.lang a,a[hreflang],.hd__lang a')){send('lang_switch',{language:a.getAttribute('hreflang')||(/\/en\//.test(h)?'en':'ja')});return}
    const s=slug(h);
    if(s&&a.closest('.cc,.hs,.docs,.doc,.svl,.alls,.related,.col-card,.drow,.dgrp,.tc')){
      const list=a.closest('#hsColP')?'top_popular':a.closest('#hsColN')?'top_new':a.closest('.related')?'related':a.closest('.alls')?'top_all_services':(a.closest('section')&&a.closest('section').id)||location.pathname;
      const box=a.closest('.col-card')?a.closest('.col-card').parentElement:a.parentElement,it=a.closest('.col-card')||a;send('select_content',{content_type:s[0],item_id:s[1],list_name:list,index:box?[...box.children].indexOf(it)+1:0});
    }
  });
  const f=document.querySelector('form#form,form.form:not(#dlform)');
  if(f){let st=false;f.addEventListener('focusin',e=>{if(st||(e.target.name||'').charAt(0)==='_')return;st=true;send('form_start_contact',{form_language:document.documentElement.lang||'ja'})})}
  const cm=location.pathname.match(/^\/column\/([^\/]+)\/?/);
  if(cm){const done={};const chk=()=>{const h=document.documentElement;const p=(scrollY+innerHeight)/h.scrollHeight*100;[25,50,75,100].forEach(v=>{if(!done[v]&&p>=v-(v===100?3:0)){done[v]=1;send('read_progress',{percent:v,item_id:cm[1]})}})};addEventListener('scroll',chk,{passive:true})}
})();
/* スマホ下の固定ボタン：最初の画面を過ぎたら出す */
(function(){var b=document.querySelector('.sbar');if(!b)return;var f=function(){b.classList.toggle('on',window.scrollY>window.innerHeight*0.6)};window.addEventListener('scroll',f,{passive:true});f()})();
/* 言語の切り替え：外を押す・Escで閉じる */
(function(){var d=document.querySelector('.lsw');if(!d)return;document.addEventListener('click',function(e){if(d.open&&!d.contains(e.target))d.open=false});document.addEventListener('keydown',function(e){if(e.key==='Escape'&&d.open){d.open=false;d.querySelector('summary').focus()}})})();
