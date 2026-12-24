const $ = s => document.querySelector(s), yen = n => n.toLocaleString('ja-JP') + '円';
const ic = n => `<svg aria-hidden="true"><use href="#i-${n}"/></svg>`;
const P = id => PRODUCTS.find(p => p.id === id), img = (id, alt = '', lazy = 1) => `<img src="img/${id}.webp" alt="${alt}" width="1000" height="1000"${lazy ? ' loading="lazy"' : ''}>`;
const low = p => Math.min(...p.opts.map(o => o[1]));
const price = p => yen(low(p)) + (p.opts.some(o => o[1] !== low(p)) ? 'から' : '');
const FREE = 11000, SHIP = 880; // 送料の条件（仮）

/* ---- 保存（この端末だけ） ---- */
const load = (k, d) => { try { return JSON.parse(localStorage.getItem(k)) || d } catch { return d } };
const keep = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)) } catch {} };
let cart = load('mstore-cart', []).filter(l => P(l.id)?.opts[l.o]), saved = load('mstore-saved', []).filter(P);
const lines = () => cart.map((l, i) => ({ ...l, i, p: P(l.id), sum: P(l.id).opts[l.o][1] * l.q }));
const total = () => lines().reduce((a, l) => a + l.sum, 0), ship = () => total() >= FREE || !cart.length ? 0 : SHIP;
const seller = p => p.cat === 'wine' ? '見本ワイン輸入（酒類販売の免許がある会社）' : p.brand + ' 日本販売窓口';
const hasWine = () => cart.some(l => P(l.id).cat === 'wine');

function badge() {
  const n = cart.reduce((a, l) => a + l.q, 0);
  $('#cartN').textContent = n; $('#cartN').hidden = !n; $('#savedN').textContent = saved.length; $('#savedN').hidden = !saved.length;
  keep('mstore-cart', cart); keep('mstore-saved', saved);
}
function toast(t) { const e = $('#toast'); e.textContent = t; e.classList.add('on'); clearTimeout(toast.t); toast.t = setTimeout(() => e.classList.remove('on'), 2200) }
function add(id, o = 0, q = 1) {
  const l = cart.find(x => x.id === id && x.o === o); l ? l.q = Math.min(9, l.q + q) : cart.push({ id, o, q });
  badge(); openCart();
}

/* ---- 部品 ---- */
const saveBtn = p => `<button class="sv${saved.includes(p.id) ? ' on' : ''}" data-save="${p.id}" aria-pressed="${saved.includes(p.id)}" aria-label="${p.name}を保存">${ic('save')}</button>`;
const card = p => `<article class="card"><div class="badges">${p.isNew ? '<span class="bd n">NEW</span>' : ''}${p.cat === 'wine' ? '<span class="bd">20歳から</span>' : ''}</div>${saveBtn(p)}
<a href="#p-${p.id}" style="display:contents"><div class="ph">${img(p.id, p.name)}</div></a>
<div class="tx"><small>${p.brand}・${p.from}</small><h3>${p.name}</h3><small>${p.opts[0][0]}${p.opts.length > 1 ? `・${p.optName}${p.opts.length}種類` : ''}</small><p class="pr">${price(p)} <small>税込</small></p></div></article>`;
const rail = (key, title, tabs) => `<section class="sec" data-rail="${key}"><div class="rh"><h2 style="margin-bottom:20px">${title}</h2><div class="arrows"><button data-mv="-1" aria-label="前へ">${ic('l')}</button><button data-mv="1" aria-label="次へ">${ic('r')}</button></div></div>
<div class="tabs">${tabs.map((t, i) => `<button class="tab" data-tab="${i}" aria-pressed="${!i}">${t[0]}</button>`).join('')}</div><div class="rail" tabindex="0" aria-label="${title}">${tabs[0][1].map(card).join('')}</div></section>`;
const byCat = c => PRODUCTS.filter(p => c === 'gift' ? p.gift : p.cat === c);
const newFirst = a => [...a].sort((x, y) => (y.isNew || 0) - (x.isNew || 0));
const RAILS = {
  fresh: [['すべて', newFirst(PRODUCTS).slice(0, 8)], ['革', newFirst(byCat('leather'))], ['ワイン', newFirst(byCat('wine'))], ['暮らし', newFirst(byCat('living'))]],
  gift: [['1万円まで', PRODUCTS.filter(p => p.gift && low(p) <= 10000)], ['1万〜3万円', PRODUCTS.filter(p => p.gift && low(p) > 10000 && low(p) <= 30000)], ['3万円から', PRODUCTS.filter(p => p.gift && low(p) > 30000)]]
};

/* ---- 画面 ---- */
const V = {};
V.home = () => `
<div class="heroW"><p>海外の作り手から、日本ではじめて届く品を集めました</p>
<section class="hero"><picture><source media="(max-width:700px)" srcset="img/hero-sp.webp"><img src="img/hero.webp" alt="窓の光が入る部屋の木のベンチに、革のバッグとワイン、花器が並んでいる" width="2000" height="1000"></picture>
<div><h1>まだ日本にない、<br>いいもの。</h1><p>革のバッグ、ワイン、暮らしの道具。</p><a class="pill w" href="#shop">商品を見る</a></div></section>
<ul class="trust"><li>${ic('back')}30日間 返品できます</li><li>${ic('truck')}${yen(FREE)}以上で送料無料</li><li>${ic('box')}ギフト包装</li></ul></div>
<section class="sec"><h2>いま、日本で試している商品</h2><div class="cards">${['tote', 'spark', 'scarf'].map(i => card(P(i))).join('')}</div></section>
<section class="find"><h2>自分に合う一品をさがす</h2><div><a class="pill" href="#compare">ワインを比較</a><a class="pill w" href="#quiz">30秒で贈りもの診断</a></div></section>
<section class="tiles">${[['t1', 'shop-leather', '長く使う、革のもの', 'バッグ・財布・カードケース'], ['t2', 'shop-wine', '今夜の一本', '赤・白・泡と、飲みくらべ'], ['t3', 'shop-living', '部屋に置きたいもの', 'スカーフ・ガラス・花器']].map(t => `<a href="#${t[1]}"><div class="ph"><img src="img/${t[0]}.webp" alt="" width="900" height="1125" loading="lazy"></div><div class="tx"><span class="go">${t[2]}${ic('go')}</span><small>${t[3]}</small></div></a>`).join('')}</section>
<section class="sec"><h2>カテゴリーからさがす</h2><div class="cats">${CATS.map(c => `<a href="#shop-${c.id}">${img(c.img)}<span>${c.name}</span></a>`).join('')}</div></section>
${rail('fresh', '新しく入った商品', RAILS.fresh)}
${rail('gift', '予算から選ぶ贈りもの', RAILS.gift)}
<section class="set">${img('giftset', '赤白ワインとリボンをかけた箱')}<div><h2>赤と白、1本ずつ。</h2><p>肉の日に赤、魚の日に白。好みがわからない相手にも贈りやすい組み合わせを、箱に入れてお届けします。</p><b>7,700円 <small>税込</small></b><a class="pill" href="#p-giftset">セットを見る</a></div></section>
<section class="sec"><h2>MICHINARIストアの4つの約束</h2><ul class="pro">${[['check', '売り主がわかる', '誰が作り、誰が売るのかを、すべての商品に書きます。'], ['back', '30日間 返品できます', '届いて違うと感じたら、30日以内にお知らせください。ワインは未開封に限ります。'], ['truck', '送料がわかりやすい', `${yen(FREE)}以上は無料、それ以外は全国一律${yen(SHIP)}です。`], ['box', '贈りものの用意', '箱とリボン、カードを選べます。値段のわかる紙は入れません。']].map(x => `<li>${ic(x[0])}<h3>${x[1]}</h3><p>${x[2]}</p></li>`).join('')}</ul></section>
<section class="biz"><h2>こんなお店のサイトを、つくりませんか。</h2><div><p>このデモは、MICHINARIが構成・文章・画像・画面づくりまで行いました。</p><a class="pill w" href="/works/">制作例の説明を見る</a></div></section>`;

let F = { price: 'all', sort: 'new' };
V.shop = c => {
  const cat = CATS.find(x => x.id === c); let a = cat ? byCat(c) : [...PRODUCTS];
  if (F.price !== 'all') { const [lo, hi] = F.price.split('-').map(Number); a = a.filter(p => low(p) > lo && low(p) <= hi) }
  a = F.sort === 'new' ? newFirst(a) : a.sort((x, y) => (low(x) - low(y)) * (F.sort === 'up' ? 1 : -1));
  return `<p class="crumb"><a href="#home">ホーム</a> / ${cat ? cat.name : 'すべての商品'}</p><section class="sec" style="padding-top:14px"><h2>${cat ? cat.name : 'すべての商品'}</h2>
<div class="bar"><div class="tabs">${[['', 'すべて'], ...CATS.map(x => [x.id, x.name])].map(x => `<a class="tab" style="display:grid;place-items:center" href="#shop${x[0] && '-' + x[0]}" aria-pressed="${(c || '') === x[0]}">${x[1]}</a>`).join('')}</div>
<div><select id="fPrice" aria-label="価格">${[['all', '価格：すべて'], ['0-10000', '1万円まで'], ['10000-30000', '1万〜3万円'], ['30000-999999', '3万円から']].map(o => `<option value="${o[0]}"${F.price === o[0] ? ' selected' : ''}>${o[1]}</option>`).join('')}</select>
<select id="fSort" aria-label="並べ替え">${[['new', '新しい順'], ['up', '安い順'], ['down', '高い順']].map(o => `<option value="${o[0]}"${F.sort === o[0] ? ' selected' : ''}>${o[1]}</option>`).join('')}</select></div></div>
<p style="margin-bottom:12px"><small>${a.length}点</small></p>${a.length ? `<div class="cards">${a.map(card).join('')}</div>` : `<div class="empty"><p>この条件に合う商品はありません。</p><button class="pill" id="fReset">価格の条件を外す</button></div>`}</section>`;
};

let sel = { id: '', o: 0, q: 1 };
V.p = id => {
  const p = P(id); if (!p) return V.home(); if (sel.id !== id) sel = { id, o: 0, q: 1 };
  const c = CATS.find(x => x.id === p.cat);
  return `<p class="crumb"><a href="#home">ホーム</a> / <a href="#shop-${c.id}">${c.name}</a> / ${p.name}</p>
<section class="pd"><div class="gal"><ul tabindex="0" aria-label="商品の写真">${[p.id, p.id + '-2'].map((x, i) => `<li>${img(x, p.name + (i ? '（近くから）' : ''), 0)}</li>`).join('')}</ul><div class="arrows"><button data-g="-1" aria-label="前の写真">${ic('l')}</button><button data-g="1" aria-label="次の写真">${ic('r')}</button></div></div>
<div class="buy"><div class="top"><div>${p.isNew ? '<span class="bd n">NEW</span>' : ''}<span class="bd">テスト販売</span></div><button class="sv${saved.includes(id) ? ' on' : ''}" style="position:static" data-save="${id}" aria-pressed="${saved.includes(id)}" aria-label="保存する">${ic('save')}</button></div>
<small>${p.brand}・${p.from}</small><h1>${p.name}</h1><p>${p.tag}</p><p class="price" id="pPrice"></p><small>税込${p.was ? '・' + p.was : ''}</small><p class="seller">販売元：<b>${seller(p)}</b></p>
<fieldset><legend>${p.optName}</legend><div class="ops">${p.opts.map((o, i) => `<button class="op" data-o="${i}" aria-pressed="${sel.o === i}">${o[0]}</button>`).join('')}</div></fieldset>
<fieldset><legend>数量</legend><div class="qty"><button data-q="-1" aria-label="減らす">−</button><span id="pQ">1</span><button data-q="1" aria-label="増やす">+</button></div> <small style="margin-left:10px">今回の入荷：残り${p.left}点</small></fieldset>
<button class="pill red add" id="pAdd"></button>
<ul class="perks"><li>${ic('back')}${p.cat === 'wine' ? '未開封なら30日間 返品できます' : '30日間 返品できます'}</li><li>${ic('truck')}${yen(FREE)}以上で送料無料、日時指定できます</li><li>${ic('box')}ギフト包装を選べます</li></ul>
${p.cat === 'wine' ? '<p class="warn">20歳未満の方の飲酒は法律で禁止されています。20歳未満の方にはお酒を販売しません。</p>' : ''}
<div style="margin-top:18px"><details open><summary>大きさ・素材</summary><div><dl class="sp">${p.spec.map(s => `<div><dt>${s[0]}</dt><dd>${s[1]}</dd></div>`).join('')}</dl></div></details>
<details><summary>配送と包装</summary><div>ご注文から2〜4営業日で発送します。送料は全国一律${yen(SHIP)}、${yen(FREE)}以上で無料です。</div></details>
<details><summary>返品・交換</summary><div>届いてから30日以内にご連絡ください。${p.cat === 'wine' ? '開封したワインは返品できません。' : '使った跡のある品は返品できません。'}</div></details>
<details><summary>販売元について</summary><div>この商品を売るのは「${seller(p)}」です。MICHINARIは売り場の運営と、お問い合わせの取り次ぎを担当します。本番では、販売元の住所、連絡先、返品の条件をここに載せます。</div></details>
<details><summary>作り手について</summary><div>${p.brand}（${p.from}）は、このデモのために作った架空のブランドです。本番のサイトでは、作り手の写真と話を載せます。</div></details></div></div></section>
<section class="sec"><h2>一緒に選びたい品</h2><div class="pairs">${p.pair.map(P).map(x => `<div class="pair"><a href="#p-${x.id}" style="grid-row:span 2">${img(x.id, x.name)}</a><div><h3>${x.name}</h3><small>${x.opts[0][0]}・${yen(x.opts[0][1])}</small></div><div><button class="pill line" data-add="${x.id}">カートに追加</button></div></div>`).join('')}</div></section>
<section class="sec"><h2>${p.name}の、3つのいいところ</h2><div class="good">${img(p.id + '-2', '')}<ul>${p.good.map(g => `<li><h3>${g[0]}</h3><p>${g[1]}</p></li>`).join('')}</ul></div></section>
${p.wine ? `<section class="sec"><h2>ほかのワインと比べる</h2>${cmp()}</section>` : ''}
<section class="sec"><h2>レビュー</h2><div class="empty"><p style="margin:0">レビューはまだありません。販売を始めたら、購入した方の声をここに載せます。</p></div></section>
<div class="sticky"><div><b id="sPrice"></b><br><small>${p.name}</small></div><button class="pill red" id="sAdd">カートに追加</button></div>`;
};
function pSync() {
  const p = P(sel.id), s = p.opts[sel.o][1]; $('#pPrice').textContent = yen(s); $('#pQ').textContent = sel.q; $('#pAdd').textContent = 'カートに追加・' + yen(s * sel.q); $('#sPrice').textContent = yen(s * sel.q);
  document.querySelectorAll('.op').forEach((b, i) => b.setAttribute('aria-pressed', i === sel.o));
}
const dots = n => `<span class="dots" role="img" aria-label="5段階の${n}">${[1, 2, 3, 4, 5].map(i => `<i class="${i <= n ? 'on' : ''}"></i>`).join('')}</span>`;
const cmp = () => { const w = ['red', 'white', 'spark'].map(P), row = (t, f) => `<tr><th scope="row">${t}</th>${w.map(p => `<td>${f(p)}</td>`).join('')}</tr>`;
  return `<div class="scroll" tabindex="0" aria-label="ワインの比較表"><table class="cmp"><thead><tr><th></th>${w.map(p => `<th scope="col"><a href="#p-${p.id}">${img(p.id, '')}${p.name}</a></th>`).join('')}</tr></thead><tbody>${row('価格', p => yen(low(p)))}${row('味わい', p => p.wine[0])}${row('重さ', p => dots(p.wine[1]))}${row('さわやかさ', p => dots(p.wine[2]))}${row('合う料理', p => p.wine[3])}${row('飲みごろ', p => p.wine[4])}${row('', p => `<button class="pill line" style="padding:6px 16px;min-height:46px" data-add="${p.id}">カートに追加</button>`)}</tbody></table></div>` };
V.compare = () => `<section class="sec"><h2>ワインを比べる</h2>${cmp()}</section>`;

const Q = [['どなたへの贈りものですか？', [['お酒が好きな方', 'wine'], ['仕事でお世話になった方', 'work'], ['家族やパートナー', 'love'], ['自分に', 'self']]], ['ご予算は？', [['1万円まで', [0, 10000]], ['1万〜3万円', [10000, 30000]], ['3万円から', [30000, 1e9]]]], ['どちらがよろこばれそうですか？', [['使うたびに思い出すもの', 'keep'], ['その日に楽しめるもの', 'now']]]];
let qa = [];
V.quiz = () => {
  if (qa.length < 3) { const [t, o] = Q[qa.length]; return `<section class="nar"><div class="prog"><i style="width:${(qa.length + 1) / 3 * 100}%"></i></div><small>${qa.length + 1} / 3</small><h1>${t}</h1><div class="qz">${o.map((x, i) => `<button data-a="${i}">${x[0]}${ic('r')}</button>`).join('')}</div>${qa.length ? '<p style="margin-top:18px"><button class="rm" id="qBack">ひとつ前に戻る</button></p>' : ''}</section>` }
  const who = Q[0][1][qa[0]][1], [lo, hi] = Q[1][1][qa[1]][1], how = Q[2][1][qa[2]][1];
  const like = { wine: ['spark', 'giftset', 'decanter', 'glasses', 'red', 'white'], work: ['cardcase', 'giftset', 'wallet', 'glasses', 'spark'], love: ['scarf', 'shoulder', 'vase', 'tote', 'spark'], self: ['tote', 'wallet', 'glasses', 'red', 'vase'] }[who];
  const sc = p => (like.includes(p.id) ? 12 - like.indexOf(p.id) : 0) + ((how === 'now') === (p.cat === 'wine') ? 5 : 0);
  const r = PRODUCTS.filter(p => low(p) > lo && low(p) <= hi).sort((a, b) => sc(b) - sc(a)).slice(0, 3);
  return `<section class="sec"><h2>${Q[0][1][qa[0]][0]}${who === 'self' ? '' : 'へ'}のおすすめ</h2><div class="cards">${r.map(card).join('')}</div><p style="margin-top:22px"><button class="pill line" id="qAgain">もう一度診断する</button></p></section>`;
};
V.saved = () => `<section class="sec"><h2>保存した商品</h2>${saved.length ? `<div class="cards">${saved.map(P).map(card).join('')}</div>` : `<div class="empty"><p>しおりのマークを押すと、ここに保存されます。</p><a class="pill" href="#shop">商品を見る</a></div>`}</section>`;

const lineHtml = l => `<div class="ln">${img(l.id, l.p.name)}<div><h3>${l.p.name}</h3><small>${l.p.opts[l.o][0]}<br>販売元：${seller(l.p)}</small></div><b style="font-weight:600">${yen(l.sum)}</b><div><div class="qty"><button data-lq="${l.i},-1" aria-label="減らす">−</button><span>${l.q}</span><button data-lq="${l.i},1" aria-label="増やす">+</button></div></div><button class="rm" data-rm="${l.i}">削除</button></div>`;
const sumHtml = () => `<div class="sum"><div><span>小計</span><span>${yen(total())}</span></div><div><span>送料</span><span>${ship() ? yen(ship()) : '無料'}</span></div><div class="t"><span>合計 <small>税込</small></span><span>${yen(total() + ship())}</span></div></div>`;
let ck = { gift: false, age: false };
V.checkout = () => {
  if (!cart.length) return `<section class="nar"><h1>カートは空です</h1><a class="pill" href="#shop">商品を見る</a></section>`;
  const w = hasWine(), can = !w || ck.age;
  return `<section class="nar"><h1>購入手続き</h1><p>流れを確かめるための画面です。お名前やカード番号は入力しません。</p>
<div class="box"><h2>ご注文の商品</h2>${lines().map(lineHtml).join('')}</div>
<div class="box"><h2>お届け先</h2><p>見本 太郎 様<br>東京都渋谷区（見本の住所）</p></div>
<div class="box"><h2>包装</h2><label class="ck"><input type="checkbox" id="ckGift"${ck.gift ? ' checked' : ''}>箱とリボンをかける（無料）</label></div>
<div class="box"><h2>お支払い</h2><p>本番では、クレジットカードなどの決済画面がここに入ります。</p></div>
${w ? `<div class="box"><h2>年齢の確認</h2><p>お酒が入っています。20歳未満の方にはお酒を販売しません。</p><label class="ck"><input type="checkbox" id="ckAge"${ck.age ? ' checked' : ''}>私は20歳以上です</label></div>` : ''}
<div class="box">${sumHtml()}<button class="pill red add" id="order"${can ? '' : ' disabled'} style="margin-bottom:4px">${can ? '注文を試す（請求されません）' : '年齢を確認してください'}</button></div></section>`;
};
V.done = () => `<section class="nar"><h1>注文の流れはここまでです</h1><p>これはデモサイトなので、注文も請求もされていません。本番では、ここに注文番号を出し、確認のメールを送ります。</p><p style="margin-top:24px"><a class="pill" href="#home">トップに戻る</a></p></section>`;
V.law = () => { const t = rows => `<table class="law">${rows.map(r => `<tr><th scope="row">${r[0]}</th><td>${r[1]}</td></tr>`).join('')}</table>`;
  return `<section class="nar"><h1>特定商取引法に基づく表記</h1><p>デモサイトなので、実際の販売者はいません。本番のサイトでは、このページに次の項目を載せます。</p>
<h2>売り主（出品する企業ごと）</h2>${t([['販売業者', '会社の正式な名前'], ['責任者', '販売の責任者の名前'], ['所在地・電話番号', '売り主の住所と電話番号'], ['商品の価格', '各商品ページに税込で表示'], ['送料', `例：全国一律${yen(SHIP)}、${yen(FREE)}以上で無料`], ['お届けの時期', '例：注文から2〜4営業日で発送'], ['返品・交換', '例：届いてから30日以内。ワインは未開封に限る'], ['お酒の免許', '免許の内容と販売場（お酒を売る場合）']])}
<h2>売り場の運営</h2>${t([['運営', '売り場を運営する会社の名前'], ['支払い方法と時期', '使える決済と、請求の時期'], ['困ったときの窓口', '売り主と連絡がとれないときの相談先']])}</section>` };

/* ---- 引き出し ---- */
let back = null;
function open(id) { closeAll(); back = document.activeElement; $('#shade').hidden = false; $(id).hidden = false; document.body.style.overflow = 'hidden'; $(id).querySelector('input,button')?.focus() }
function closeAll() { ['#shade', '#drawer', '#menu', '#search'].forEach(x => $(x).hidden = true); document.body.style.overflow = ''; if (back?.isConnected) back.focus({ preventScroll: true }); back = null }
const ah = t => `<div class="ah">${t}<button class="ic" data-x aria-label="閉じる">${ic('x')}</button></div>`;
function drawCart() { const r = FREE - total(); $('#drawer').innerHTML = ah('カート') + (cart.length ? `<p><small>${r > 0 ? `あと${yen(r)}で送料無料です` : '送料無料になりました'}</small></p>${lines().map(lineHtml).join('')}<div class="bt">${sumHtml()}<a class="pill red" href="#checkout">購入手続きへ</a></div>` : `<div class="empty"><p>カートは空です。</p><a class="pill" href="#shop">商品を見る</a></div>`) }
function openCart() { drawCart(); open('#drawer') }
$('#menu').innerHTML = ah('メニュー') + `<ul>${[['shop', 'すべての商品'], ...CATS.map(c => ['shop-' + c.id, c.name]), ['quiz', '30秒で贈りもの診断'], ['compare', 'ワインを比べる']].map(x => `<li><a href="#${x[0]}">${x[1]}${ic('r')}</a></li>`).join('')}</ul>`;
$('#nav').innerHTML = CATS.map(c => ['shop-' + c.id, c.name]).map(x => `<a href="#${x[0]}">${x[1]}</a>`).join('');
$('#search').innerHTML = ah('商品をさがす') + `<input type="search" id="sq" aria-label="さがす言葉" placeholder="例：赤ワイン、財布、贈りもの"><div class="hits" id="hits"></div>`;
const norm = s => s.normalize('NFKC').toLowerCase();
function hits() { const q = norm($('#sq').value).split(/\s+/).filter(Boolean), r = PRODUCTS.filter(p => { const t = norm([p.name, p.brand, p.from, p.tag, CATS.find(c => c.id === p.cat).name, p.gift ? 'ギフト 贈りもの プレゼント' : '', p.id === 'red' ? '赤ワイン' : p.id === 'white' ? '白ワイン' : p.id === 'spark' ? 'スパークリング' : '', p.cat === 'leather' ? '革 レザー' : ''].join(' ')); return q.every(x => t.includes(x)) });
  $('#hits').innerHTML = r.length ? r.map(p => `<a class="hit" href="#p-${p.id}">${img(p.id)}<span>${p.name}<br><small>${price(p)}</small></span></a>`).join('') : '<p>見つかりませんでした。別の言葉でお試しください。</p>' }
$('#foot').innerHTML = `<div class="f"><div><img src="img/logo-wordmark-white.webp" alt="michinari" width="720" height="143"><p>海外の作り手と、日本の暮らしをつなぐ売り場。</p></div>
<div><h3>商品</h3><ul>${CATS.map(c => `<li><a href="#shop-${c.id}">${c.name}</a></li>`).join('')}</ul></div><div><h3>選ぶ</h3><ul><li><a href="#quiz">贈りもの診断</a></li><li><a href="#compare">ワインを比べる</a></li><li><a href="#saved">保存した商品</a></li></ul></div><div><h3>ストアについて</h3><ul><li><a href="/works/">このデモについて</a></li><li><a href="#law">特定商取引法に基づく表記</a></li><li><a href="https://michinari-inc.jp/">MICHINARIのサイト</a></li></ul></div></div>
<p class="age">20歳未満の方の飲酒は法律で禁止されています。このサイトはデモで、お店・ブランド名・商品・価格はすべて架空の見本です。写真は3Dで作った画像です。</p>`;

/* ---- 画面の切り替えと操作 ---- */
let cur = '';
function show(top = true) {
  const h = location.hash.slice(1) || 'home', [k, ...r] = h.split('-'), a = r.join('-'), name = V[k] ? k : 'home';
  if (h === 'quiz' && cur !== 'quiz') qa = [];
  cur = h; $('#main').innerHTML = V[name](a); document.body.classList.toggle('hasSticky', name === 'p'); if (name === 'p' && P(a)) pSync();
  if (top) { closeAll(); scrollTo(0, 0) }
}
addEventListener('hashchange', () => show());
addEventListener('keydown', e => {
  if (e.key === 'Escape') closeAll();
  if (e.key === 'Tab') { const d = [...document.querySelectorAll('aside')].find(x => !x.hidden); if (d) { const f = [...d.querySelectorAll('a,button,input')], a = f[0], z = f.at(-1); if (e.shiftKey && document.activeElement === a) { z.focus(); e.preventDefault() } else if (!e.shiftKey && document.activeElement === z) { a.focus(); e.preventDefault() } } }
});
$('#shade').onclick = closeAll; $('#menuBtn').onclick = () => open('#menu'); $('#cartBtn').onclick = openCart; $('#searchBtn').onclick = () => { hits(); open('#search') }; $('#sq').oninput = hits;
document.addEventListener('change', e => { const t = e.target; if (t.id === 'fPrice') F.price = t.value; else if (t.id === 'fSort') F.sort = t.value; else if (t.id === 'ckGift') { ck.gift = t.checked; return } else if (t.id === 'ckAge') ck.age = t.checked; else return; const id = t.id; show(false); $('#' + id)?.focus() });
document.addEventListener('click', e => {
  const t = e.target.closest('button,a'); if (!t) return; const d = t.dataset;
  if (t.matches('a[href^="#"]')) { if (t.hash.slice(1) === cur) { e.preventDefault(); closeAll(); scrollTo(0, 0) } return }
  if ('x' in d) closeAll();
  else if (d.save) { const i = saved.indexOf(d.save); i < 0 ? saved.push(d.save) : saved.splice(i, 1); badge(); toast(i < 0 ? '保存しました' : '保存を取り消しました'); document.querySelectorAll(`[data-save="${d.save}"]`).forEach(b => { b.classList.toggle('on', i < 0); b.setAttribute('aria-pressed', i < 0) }); if (cur === 'saved') show(false) }
  else if (d.add) add(d.add);
  else if (d.tab) { const s = t.closest('[data-rail]'); s.querySelectorAll('.tab').forEach(b => b.setAttribute('aria-pressed', b === t)); const r = s.querySelector('.rail'); r.innerHTML = RAILS[s.dataset.rail][d.tab][1].map(card).join(''); r.scrollLeft = 0 }
  else if (d.mv) { const r = t.closest('[data-rail]').querySelector('.rail'); r.scrollBy({ left: d.mv * r.clientWidth * .8, behavior: 'smooth' }) }
  else if (d.g) { const u = t.closest('.gal').querySelector('ul'); u.scrollTo({ left: u.scrollLeft > 10 ? 0 : u.clientWidth, behavior: 'smooth' }) }
  else if (d.o) { sel.o = +d.o; pSync() } else if (d.q) { sel.q = Math.max(1, Math.min(9, sel.q + +d.q)); pSync() }
  else if (t.id === 'pAdd' || t.id === 'sAdd') add(sel.id, sel.o, sel.q);
  else if (d.lq || d.rm) { const [i, n] = d.lq ? d.lq.split(',').map(Number) : [+d.rm, -99]; cart[i].q = Math.min(9, cart[i].q + n); if (cart[i].q < 1) cart.splice(i, 1); badge(); const inD = !$('#drawer').hidden; drawCart(); if (cur === 'checkout') show(false); const s = d.lq ? `[data-lq="${d.lq}"]` : '[data-x]'; (inD ? $('#drawer') : $('#main')).querySelector(s)?.focus() }
  else if (d.a) { qa.push(+d.a); show() } else if (t.id === 'qBack') { qa.pop(); show() } else if (t.id === 'qAgain') { qa = []; show() }
  else if (t.id === 'fReset') { F.price = 'all'; show(false) }
  else if (t.id === 'order') { cart = []; ck = { gift: false, age: false }; badge(); location.hash = 'done' }
});
badge(); show(false);
