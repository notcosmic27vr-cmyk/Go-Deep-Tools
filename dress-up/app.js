/* Wardrobe state, controls and pictures. The 3D model code (geo, init, paint, meshes) is in model.js and runs first. */
const KEY = 'yeep-dress-up';
const BODY0 = 'bodyColor_blue', EYE0 = 'eyeColor_yellow';
const TABS = [['sets', 'Outfits'], ['pieces', 'Pieces'], ['hair', 'Hair'], ['color', 'Colors'], ['shop', 'Shop'], ['looks', 'Saved']];
const PIECE_SLOTS = [...CLOTH, 'zipper'];
const NO_PRICE = 'Not on the tree';
const calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
const pick = a => a[Math.floor(Math.random() * a.length)];
const usd = tag => { const m = /\$(\d+)/.exec(tag || ''); return m ? +m[1] : null };
const coins = tag => { const m = /([\d,]+)\s*coins/.exec(tag || ''); return m ? +m[1].replace(/,/g, '') : null };
let looks = [], past = [], next = [], filter = 'all', scene = true, clear = false, extras = null, live3d = false, downloads = null;

/* ---------- state ---------- */
/* Body zones from the game's cosmetic list: pieces that share a zone can't be worn together (hats and hair both use the head). */
const ZN = id => PC[id]?.z || [];
function clash(id) {
  const gone = [];
  for (const s of Object.keys(st.slots)) { const o = st.slots[s]; if (o !== id && PC[o].slot !== PC[id].slot && ZN(o).some(z => ZN(id).includes(z))) { gone.push(PC[o].n); delete st.slots[s] } }
  if (gone.length) say(`Took off ${gone.join(', ')}: it uses the same spot`);
}
const snap = () => ({ slots: { ...st.slots }, body: st.body, eye: st.eye });
const same = (a, b) => JSON.stringify(tidy(a)) === JSON.stringify(tidy(b));
/* Keeps only things that exist, in a fixed order, so old saves always load. */
function tidy(v) {
  const slots = {};
  const used = new Set();
  for (const s of [...PIECE_SLOTS, 'hair']) { const id = v?.slots?.[s]; if (PC[id]?.slot === s && !ZN(id).some(z => used.has(z))) { slots[s] = id; ZN(id).forEach(z => used.add(z)) } }
  const has = (list, id) => list.some(c => c.id === id);
  return { slots, body: has(DATA.colors.body, v?.body) ? v.body : BODY0, eye: v?.eye === null || has(DATA.colors.eye, v?.eye) ? v.eye : EYE0 };
}
function store() {
  try { localStorage.setItem(KEY, JSON.stringify({ now: snap(), looks, scene, clear })) } catch { }
}
function show() { if (live3d) sync(); else ui(); store() }
function change(fn) {
  const before = snap(); fn();
  if (!same(before, snap())) { past.push(before); if (past.length > 60) past.shift(); next = [] }
  show();
}
function step(from, to) {
  if (!from.length) return;
  to.push(snap()); Object.assign(st, tidy(from.pop())); show();
}
const setWorn = S => S.ids.filter(i => st.slots[PC[i].slot] === i).length;
function wear(id) { change(() => { const s = PC[id].slot; if (st.slots[s] === id) delete st.slots[s]; else { st.slots[s] = id; clash(id) } }) }
function wearSet(id) {
  const S = DATA.sets.find(s => s.id === id), on = setWorn(S) === S.ids.length;
  change(() => { CLOTH.forEach(s => delete st.slots[s]); if (!on) S.ids.forEach(i => st.slots[PC[i].slot] = i); S.ids.forEach(i => { if (!on) clash(i) }) });
}
function randomColours() { st.body = pick(DATA.colors.body).id; st.eye = pick(DATA.colors.eye).id }
function randomLook() {
  change(() => {
    st.slots = {};
    if (Math.random() < .6) pick(DATA.sets).ids.forEach(i => st.slots[PC[i].slot] = i);
    else CLOTH.forEach(s => { const L = DATA.pieces.filter(p => p.slot === s); if (L.length && Math.random() < .55) st.slots[s] = pick(L).id });
    const hair = DATA.pieces.filter(p => p.slot === 'hair');
    if (hair.length && Math.random() < .8) { const h = pick(hair).id; if (!Object.values(st.slots).some(o => ZN(o).some(z => ZN(h).includes(z)))) st.slots.hair = h }
    randomColours();
  });
}
/* Cost of the look: whole priced outfits, priced single items and colors. */
function price() {
  let total = 0, cash = 0; const covered = new Set(), parts = [], lines = [];
  for (const S of DATA.sets) {
    const c = coins(S.tag), u = usd(S.tag), n = setWorn(S);
    if (c !== null && n === S.ids.length) { total += c; lines.push(`${S.n} outfit ${c.toLocaleString()}`); S.ids.forEach(i => covered.add(i)) }
    if (u !== null && n) { S.ids.forEach(i => covered.add(i)); if (n === S.ids.length) cash += u; else parts.push(`${S.n} bundle $${u}`) }
  }
  let unpriced = 0;
  for (const id of Object.values(st.slots)) { if (covered.has(id)) continue; const c = coins(PC[id].tag); if (c !== null) { total += c; lines.push(`${PC[id].n} ${c.toLocaleString()}`) } else if (!/free/i.test(PC[id].tag || '')) unpriced++ }
  const bc = DATA.colors.body.find(c => c.id === st.body), ec = DATA.colors.eye.find(c => c.id === st.eye);
  if (bc?.p) { total += bc.p; lines.push(`${bc.n} body color ${bc.p.toLocaleString()}`) }
  if (ec?.p) { total += ec.p; lines.push(`${ec.n} eye color ${ec.p.toLocaleString()}`) }
  return { total, cash, unpriced, parts, lines };
}


/* ---------- shop: prices, paid bundles and what clashes ---------- */
function shopPanel() {
  const setOf = id => DATA.sets.find(s => s.ids.includes(id));
  const priceOf = p => (setOf(p.id)?.tag) || p.tag || '';
  const paid = DATA.sets.filter(s => usd(s.tag) !== null);
  const rows = []; // [name, kind, coins]
  DATA.sets.forEach(s => { const c = coins(s.tag); if (c !== null) rows.push([s.n, 'Outfit', c, s.ids.length + ' pieces']) });
  DATA.pieces.forEach(p => { if (setOf(p.id)) return; const c = coins(p.tag); if (c !== null) rows.push([p.n, SLOTS[p.slot], c, '']) });
  let csum = 0;
  [['Fabric colors', DATA.colors.body], ['Eye colors', DATA.colors.eye]].forEach(([l, a]) => { const L = a.filter(c => c.p); if (L.length) { csum += L.reduce((t, c) => t + c.p, 0); rows.push([l, L.length + ' colors', L[0].p, L.map(c => c.n).join(', '), 1]) } });
  const sum = rows.filter(r => !r[4]).reduce((t, r) => t + r[2], 0) + csum;
  const none = [...DATA.sets.filter(s => usd(s.tag) === null && coins(s.tag) === null).map(s => [s.n, 'Outfit', s.ids.length + ' pieces']),
    ...DATA.pieces.filter(p => !setOf(p.id) && !priceOf(p)).map(p => [p.n, SLOTS[p.slot], ''])];
  /* pieces in different slots that use the same body spot */
  const clash = {}; DATA.pieces.forEach(p => (p.z || []).forEach(z => (clash[z] = clash[z] || []).push(p)));
  const lines = Object.values(clash).filter(L => new Set(L.map(p => p.slot)).size > 1).map(L => {
    const by = {}; L.forEach(p => (by[p.slot] = by[p.slot] || []).push(p.n));
    return `<li><b>${Object.keys(by).map(s => esc(SLOTS[s])).join(' and ')}</b> share a spot, so wearing one takes off the other. <span class="note">${Object.values(by).map(n => esc(n.join(', '))).join(' / ')}</span></li>`;
  });
  const row = r => `<li class="shoprow"><span><b>${esc(r[0])}</b> <span class="note">${esc(r[1])}${r[3] ? ', ' + esc(r[3]) : ''}</span></span><span class="amt">${r[4] ? 'each ' : ''}${r[2].toLocaleString()} coins</span></li>`;
  return `<h3>Paid bundles</h3><p class="note">Bought with real money in the game store. These are not on the research tree.</p>`
    + `<div class="grid big">${paid.map(s => card(`data-set="${s.id}"`, jpg(s.t), s.n, s.tag)).join('')}</div>`
    + `<ul class="plain">${paid.map(s => `<li><b>${esc(s.n)}</b> <span class="note">includes ${s.ids.map(i => esc(PC[i].n.replace(s.n + ' ', ''))).join(', ')}</span></li>`).join('')}</ul>`
    + `<h3>Coin prices</h3><ul class="plain shoplist">${rows.sort((x, y) => y[2] - x[2] || x[0].localeCompare(y[0])).map(row).join('')}</ul>`
    + `<p class="note">Everything with a coin price adds up to ${sum.toLocaleString()} coins.</p>`
    + `<h3>No price found</h3><p class="note">Not on the research tree, so the files give no price.</p><ul class="plain shoplist">${none.map(r => `<li class="shoprow"><span><b>${esc(r[0])}</b> <span class="note">${esc(r[1])}${r[2] ? ', ' + esc(r[2]) : ''}</span></span></li>`).join('')}</ul>`
    + `<h3>What you can wear together</h3><ul class="plain"><li>One piece per slot. A new jacket replaces the old jacket.</li>${lines.join('')}</ul>`;
}

/* ---------- controls ---------- */
const card = (attr, img, name, tag) => `<button class="it" ${attr}><img src="${img}" alt=""><b>${esc(name)}</b><small>${esc(tag)}</small></button>`;
const jpg = t => `data/${t}.jpg`;
const swatch = (attr, c) => `<button ${attr} style="--c:${c.hex}"><i></i>${esc(c.n)}<small>${c.p ? c.p + ' coins' : 'Free'}</small></button>`;
function panel() {
  let h = '';
  if (st.tab === 'sets') h = `<div class="grid big">${DATA.sets.map(s => card(`data-set="${s.id}"`, jpg(s.t), s.n, '')).join('')}</div>`;
  else if (st.tab === 'pieces') {
    const have = PIECE_SLOTS.filter(s => DATA.pieces.some(p => p.slot === s));
    h = `<div class="filters" role="group" aria-label="Show">${[['all', 'All'], ...have.map(s => [s, SLOTS[s]])].map(([k, l]) => `<button data-f="${k}" aria-pressed="${filter === k}">${esc(l)}</button>`).join('')}</div>`
      + have.filter(s => filter === 'all' || filter === s).map(s => `<h3>${esc(SLOTS[s])}</h3><div class="grid">${DATA.pieces.filter(p => p.slot === s).map(p => card(`data-p="${p.id}"`, jpg(p.t), p.n, p.tag || '')).join('')}</div>`).join('');
  }
  else if (st.tab === 'hair') h = `<div class="grid">${DATA.pieces.filter(p => p.slot === 'hair').map(p => card(`data-p="${p.id}"`, jpg(p.t), p.n, p.tag || NO_PRICE)).join('')}</div><p class="note" style="margin-top:10px">Hair and hats share the head spot, so wearing one takes off the other, like in the game.</p>`;
  else if (st.tab === 'shop') h = shopPanel();
  else if (st.tab === 'color') h = `<h3>Fabric</h3><div class="sw">${DATA.colors.body.map(c => swatch(`data-b="${c.id}"`, c)).join('')}</div><h3>Eyes</h3><div class="sw">${DATA.colors.eye.map(c => swatch(`data-e="${c.id}"`, c)).join('')}<button data-e="" style="--c:#1d3a9e"><i></i>Raw model<small>No eye color</small></button></div>`;
  else h = looks.length ? `<div class="grid big">${looks.map((l, i) => `<div class="look">${card(`data-l="${i}"`, l.img, l.name, '')}<button class="del" data-d="${i}" aria-label="Delete ${esc(l.name)}">×</button></div>`).join('')}</div>`
    : `<p class="empty">No saved looks yet. Dress your Yeep, then press <b>Save look</b> to keep it here.</p>`;
  $('panel').innerHTML = h;
  $('panel').setAttribute('aria-labelledby', 'tab-' + st.tab);
}
/* Updates what is pressed without redrawing the cards, so focus and scroll stay put. */
function ui() {
  if (!$('tabs').children.length) $('tabs').innerHTML = TABS.map(([k, l]) => `<button role="tab" id="tab-${k}" data-t="${k}" aria-controls="panel">${l}<span></span></button>`).join('');
  document.querySelectorAll('[data-t]').forEach(b => { const on = b.dataset.t === st.tab; b.setAttribute('aria-selected', on); b.tabIndex = on ? 0 : -1 });
  $('tab-looks').lastElementChild.textContent = looks.length ? ' ' + looks.length : '';
  if (!$('panel').children.length) panel();
  const press = (b, on) => b.setAttribute('aria-pressed', on);
  document.querySelectorAll('[data-set]').forEach(b => {
    const S = DATA.sets.find(s => s.id === b.dataset.set), n = setWorn(S), all = n === S.ids.length;
    press(b, all); b.querySelector('small').textContent = n && !all ? `Wearing ${n} of ${S.ids.length}` : S.tag || NO_PRICE;
  });
  document.querySelectorAll('[data-p]').forEach(b => press(b, st.slots[PC[b.dataset.p].slot] === b.dataset.p));
  document.querySelectorAll('[data-b]').forEach(b => press(b, st.body === b.dataset.b));
  document.querySelectorAll('[data-e]').forEach(b => press(b, (st.eye || '') === b.dataset.e));
  document.querySelectorAll('[data-l]').forEach(b => press(b, same(looks[b.dataset.l], snap())));
  $('undo').disabled = !past.length; $('redo').disabled = !next.length;
  const { total, cash, unpriced, parts, lines } = price(), bits = [];
  if (total) bits.push(total.toLocaleString() + ' coins'); if (cash) bits.push('$' + cash + ' bundle');
  $('cost').textContent = bits.length ? bits.join(' + ') : parts.length || unpriced ? 'No price' : 'Free';
  $('costmore').textContent = [lines.length > 1 ? lines.join(' + ') : '', ...parts.map(p => `part of the ${p}`), unpriced ? `${unpriced} ${unpriced > 1 ? 'pieces' : 'piece'} not on the tree` : ''].filter(Boolean).join(' · ');
  const ids = [...PIECE_SLOTS, 'hair'].map(s => st.slots[s]).filter(Boolean);
  $('worn').innerHTML = ids.length ? ids.map(id => `<button class="chip" data-x="${id}" aria-label="Take off ${esc(PC[id].n)}">${esc(PC[id].n)}<span aria-hidden="true">×</span></button>`).join('') : '<span class="bare">Nothing on yet. Tap an outfit to start.</span>';
  const bc = DATA.colors.body.find(c => c.id === st.body), ec = DATA.colors.eye.find(c => c.id === st.eye);
  if (bc?.p) $('worn').insertAdjacentHTML('beforeend', `<button class="chip" data-xc="body" aria-label="Back to the free body color">${esc(bc.n)} body color<span aria-hidden="true">×</span></button>`);
  if (ec?.p) $('worn').insertAdjacentHTML('beforeend', `<button class="chip" data-xc="eye" aria-label="Back to the free eye color">${esc(ec.n)} eye color<span aria-hidden="true">×</span></button>`);
}
let sayT; function say(t) { $('say').textContent = t; clearTimeout(sayT); sayT = setTimeout(() => $('say').textContent = '', 3500) }
function tab(k, focus) { st.tab = k; panel(); ui(); if (focus) $('tab-' + k).focus() }

/* ---------- camera and dig site ---------- */
const VIEWS = { front: [0, .05, 2.7, -.17], side: [2.66, .05, .45, -.17], back: [0, .05, -2.7, -.17], face: [.12, .16, 1.35, .08] };
let glide = 0;
function spin(on) { ctl.autoRotate = on; $('spin').setAttribute('aria-pressed', on) }
function look(name) {
  spin(false); cancelAnimationFrame(glide);
  const [x, y, z, ty] = VIEWS[name], from = new THREE.Spherical().setFromVector3(cam.position.clone().sub(ctl.target)), ty0 = ctl.target.y;
  const to = new THREE.Spherical().setFromVector3(new THREE.Vector3(x, y - ty, z));
  let turn = to.theta - from.theta; turn = Math.atan2(Math.sin(turn), Math.cos(turn));
  const t0 = performance.now(), ms = calm ? 1 : 450, a0 = from.theta, p0 = from.phi, r0 = from.radius;
  const go = now => {
    const k = Math.min(1, Math.max(0, (now - t0) / ms)), e = 1 - (1 - k) ** 3;
    ctl.target.y = ty0 + (ty - ty0) * e;
    cam.position.setFromSpherical(from.set(r0 + (to.radius - r0) * e, p0 + (to.phi - p0) * e, a0 + turn * e)).add(ctl.target);
    if (k < 1) glide = requestAnimationFrame(go);
  };
  go(t0);
}
/* A patch of dug-out ground under the feet, made of blocks like the game's. */
function digSite() {
  const g = new THREE.Group(), S = .2, top = -.685;
  let seed = 7; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647;
  const dirt = ['#6b4a33', '#5d3f2c', '#77543a', '#523727'], rock = ['#4c5058', '#3f434b'], spots = [];
  for (let x = -5; x <= 5; x++) for (let z = -5; z <= 5; z++) {
    const d = Math.hypot(x, z) + rnd() * .9; if (d > 5.2) continue;
    spots.push([x, 0, z, pick2(dirt)]); if (d < 4.4) spots.push([x, -1, z, rnd() < .12 ? '#e0a02c' : pick2(rnd() < .4 ? rock : dirt)]); if (d < 2.8) spots.push([x, -2, z, pick2(rock)]);
    if (d > 4.3 && Math.hypot(x, z) > 3.4 && z < 1 && rnd() < .45) spots.push([x, 1, z, pick2(dirt)]);
  }
  function pick2(a) { return a[Math.floor(rnd() * a.length)] }
  const m = new THREE.InstancedMesh(new THREE.BoxGeometry(S * .985, S * .985, S * .985), new THREE.MeshStandardMaterial({ roughness: 1 }), spots.length), M = new THREE.Matrix4();
  spots.forEach(([x, y, z, c], i) => { M.setPosition(x * S, top - S / 2 + y * S, z * S); m.setMatrixAt(i, M); m.setColorAt(i, lin(c)) });
  g.add(m);
  const c = document.createElement('canvas'); c.width = c.height = 128; const q = c.getContext('2d'), gr = q.createRadialGradient(64, 64, 6, 64, 64, 62);
  gr.addColorStop(0, 'rgba(0,0,0,.62)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); q.fillStyle = gr; q.fillRect(0, 0, 128, 128);
  const sh = new THREE.Mesh(new THREE.PlaneGeometry(1.05, .85), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false }));
  sh.rotation.x = -Math.PI / 2; sh.position.y = top + .003; g.add(sh);
  return g;
}
function setScene(on) {
  scene = on; $('scene').setAttribute('aria-pressed', on);
  if (extras) { extras.visible = on; dirty = true; ctl.maxPolarAngle = on ? 1.62 : Math.PI }
  store();
}

/* ---------- pictures ---------- */
/* Draws the current look at any size and hands back a 2D canvas; the screen view is put back straight after. */
function shoot(w, h, { bare = false, front = false } = {}) {
  const ratio = R.getPixelRatio(), pos = cam.position.clone(), quat = cam.quaternion.clone(), vis = extras.visible;
  if (front) { cam.position.set(.55, .1, 2.6); cam.lookAt(0, -.17, 0) }
  if (bare) extras.visible = false;
  const out = document.createElement('canvas'); out.width = w; out.height = h; const c = out.getContext('2d');
  try {
    R.setPixelRatio(1); R.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix(); R.render(sc, cam);
    if (!bare) { const g = c.createRadialGradient(w / 2, h * .4, 0, w / 2, h * .4, Math.max(w, h) * .75); g.addColorStop(0, '#2a3a49'); g.addColorStop(1, '#0c1319'); c.fillStyle = g; c.fillRect(0, 0, w, h) }
    c.drawImage(R.domElement, 0, 0);
  } finally {
    extras.visible = vis; cam.position.copy(pos); cam.quaternion.copy(quat); R.setPixelRatio(ratio); size(); R.render(sc, cam);
  }
  return out;
}
/* Pictures wait here until every worn piece has loaded. */
let picJobs = [];
function flushPics() { const jobs = picJobs; picJobs = []; jobs.forEach(f => f()) }
function whenDressed(f) { if (live3d && !waiting()) f(); else picJobs.push(f) }
function savePicture() {
  const cv = shoot(1600, 2000, { bare: clear });
  cv.toBlob(async b => {
    try { await downloads.save({ filename: 'yeep-look.png', data: b }); say('Picture saved') }
    catch (e) { say(e?.code === 'declined' ? 'Picture not saved' : e?.code === 'rate_limited' ? 'One at a time. Try again in a moment.' : 'This app could not save the picture') }
  }, 'image/png');
}
function saveLook() {
  if (looks.some(l => same(l, snap()))) { say('You already saved this look'); return }
  if (looks.length >= 24) { say('24 looks is the limit. Delete one first.'); return }
  const S = DATA.sets.find(s => setWorn(s) === s.ids.length), base = S ? S.n : 'Look';
  let n = 1, name = S ? base : 'Look 1'; while (looks.some(l => l.name === name)) name = `${base} ${++n}`;
  const L = { ...snap(), name, img: '' }, draw = () => { L.img = shoot(200, 200, { front: true }).toDataURL('image/jpeg', .8) };
  looks.push(L);
  if (live3d && !waiting()) draw();
  else picJobs.push(() => { if (looks.includes(L) && same(L, snap())) { draw(); if (st.tab === 'looks') { panel(); ui() } store() } });
  if (st.tab === 'looks') panel(); ui(); store(); say(`Saved as ${name}`);
}

/* ---------- events ---------- */
const PRESS = {
  rnd: randomLook, mix: () => change(randomColours), undo: () => step(past, next), redo: () => step(next, past),
  clr: () => change(() => { st.slots = {} }), keep: saveLook,
  spin: () => live3d && spin(!ctl.autoRotate), scene: () => setScene(!scene), shot: () => live3d && downloads && whenDressed(savePicture),
};
document.addEventListener('click', e => {
  const b = e.target.closest('button'); if (!b) return; const d = b.dataset;
  if (PRESS[b.id]) PRESS[b.id]();
  else if (d.t) tab(d.t);
  else if (d.f) { filter = d.f; panel(); ui(); document.querySelector(`[data-f="${filter}"]`).focus() }
  else if (d.view) live3d && look(d.view);
  else if (d.set) wearSet(d.set);
  else if (d.p || d.x) wear(d.p || d.x);
  else if (d.xc) change(() => { if (d.xc === 'body') st.body = BODY0; else st.eye = null });
  else if (d.b) change(() => { st.body = d.b });
  else if (d.e !== undefined) change(() => { st.eye = d.e || null });
  else if (d.l) change(() => Object.assign(st, tidy(looks[d.l])));
  else if (d.d) { const [gone] = looks.splice(d.d, 1); panel(); ui(); store(); say(`Deleted ${gone.name}`) }
});
/* Start fetching a card's meshes as soon as it is pointed at. */
document.addEventListener('pointerover', e => {
  const d = e.target.closest('.it')?.dataset; if (!d) return;
  (d.set ? DATA.sets.find(s => s.id === d.set).ids : d.p ? [d.p] : []).forEach(load);
});
$('clear').addEventListener('change', e => { clear = e.target.checked; store() });
$('tabs').addEventListener('keydown', e => {
  const i = TABS.findIndex(t => t[0] === st.tab), to = { ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: TABS.length - 1 }[e.key];
  if (to !== undefined) { e.preventDefault(); tab(TABS[(to + TABS.length) % TABS.length][0], true) }
});
addEventListener('keydown', e => {
  if (!(e.ctrlKey || e.metaKey) || e.altKey) return; const k = e.key.toLowerCase();
  if (k === 'z' || k === 'y') { e.preventDefault(); k === 'y' || e.shiftKey ? step(next, past) : step(past, next) }
});

/* ---------- start ---------- */
function start(kept) {
  let v = kept?.now ? kept : null;
  if (!v) try { v = JSON.parse(localStorage.getItem(KEY)) } catch { }
  Object.assign(st, tidy(v?.now));
  if (!v?.now) DATA.sets.find(s => s.id === 'mineCaptain')?.ids.forEach(i => st.slots[PC[i].slot] = i);
  looks = Array.isArray(v?.looks) ? v.looks.filter(l => l && typeof l.name === 'string').map(l => ({ ...tidy(l), name: l.name, img: /^data:image\/jpeg;base64,[\w+/=]+$/.test(l.img) ? l.img : '' })) : [];
  scene = v?.scene !== false; clear = !!v?.clear; $('clear').checked = clear;
  if (kept?.tab && TABS.some(t => t[0] === kept.tab)) st.tab = kept.tab;
  ui();
  start3d();
  window.claude?.use?.('downloads').then(d => { downloads = d; showPics() }).catch(() => { });
}
const showPics = () => { if (downloads && live3d) document.querySelectorAll('.pic').forEach(x => x.hidden = false) };
async function start3d() {
  await Promise.all([domReady, load('base'), ...Object.values(st.slots).map(load)]);
  if (!raw.base) { $('load').textContent = 'The avatar could not load. Check your connection and reload the page.'; return }
  try {
    init(); extras = digSite(); sc.add(extras); live3d = true; setScene(scene); sync(); showPics();
    new ResizeObserver(size).observe($('cv'));
  } catch (err) { live3d = false; $('load').textContent = 'The 3D view could not load. Check your connection and refresh, or try another browser. Everything else on this page still works.'; $('load').hidden = false }
}
const hot = window.claude?.hot;
hot?.snapshot?.(() => ({ now: snap(), looks, scene, clear, tab: st.tab }));
if (hot?.ready) hot.ready(start); else start(hot?.data ?? {});
