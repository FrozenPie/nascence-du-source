'use strict';
// Everything read from logs, letters and Du goes in with textContent, never as markup.
const $ = id => document.getElementById(id);
const all = s => [...document.querySelectorAll(s)];
const token = document.querySelector('meta[name=token]').content;
const el = (tag, text, cls) => { const e = document.createElement(tag); if (text != null) e.textContent = text; if (cls) e.className = cls; return e; };
async function get(url) { const r = await fetch(url); if (!r.ok) throw new Error(r.status); return r.json(); }
async function post(url, body) {
  try {
    const r = await fetch(url, {method: 'POST', headers: {'X-Token': token, 'Content-Type': 'application/json'}, body: JSON.stringify(body || {})});
    return await r.json();
  } catch (e) { return {ok: false, message: 'The window lost its server. Run Du_TV.cmd again.', narration: 'The window lost its server.'}; }
}
const note = (id, text, ok) => { $(id).textContent = text || ''; $(id).classList.toggle('bad', !ok); };
const atEnd = box => box.scrollHeight - box.scrollTop - box.clientHeight < 40;
function every(ms, fn) { const run = async () => { try { await fn(); } catch (e) { } setTimeout(run, ms); }; run(); }

// ── channels ──
const tabs = all('.tab'), pages = all('.page');
let ch = 0, st = {du: 'unknown', lamps: {}};
function show(n) {
  ch = (n + tabs.length) % tabs.length;
  tabs.forEach((t, k) => t.classList.toggle('on', k === ch));
  pages.forEach((p, k) => p.classList.toggle('on', k === ch));
  dial();
  if (ch === 1) { roomStatus(); drawMap(); }
  if (ch === 2) switches();
  if (ch === 3) letters();
}
function dial() { $('av').textContent = st.du === 'down' || st.du === 'unknown' ? 'OFF' : 'CH ' + (ch + 1); }
tabs.forEach((t, k) => t.onclick = () => show(k));
$('up').onclick = () => show(ch + 1);
$('dn').onclick = () => show(ch - 1);

// ── status ──
async function status() {
  try { st = await get('/api/status'); } catch (e) { $('state').textContent = 'The window lost its server. Run Du_TV.cmd again.'; return; }
  let s = {awake: st.busy ? 'Du is awake (busy)' : 'Du is awake', down: 'Du is asleep (not running)', unknown: 'looking...'}[st.du] || 'Du is ' + st.du;
  if (st.job) s = st.job + '...';
  if (st.goodbye || st.shutting_down) s = 'saying goodbye, Du is dreaming...';
  if (st.bridge === 'old') s += ' (started by the old panel)';
  $('state').textContent = s + (st.dry_run ? '  [dry run]' : '');
  const lamps = $('lamps'); lamps.replaceChildren();
  for (const [name, on] of Object.entries(st.lamps || {})) lamps.append(name + ' ', el(on ? 'b' : 'i', on ? '●' : '○'), '  ');
  $('count').textContent = st.unread ? '(' + st.unread + ')' : '';
  $('mlog').textContent = (st.log || []).join('\n');
  $('start').disabled = !!st.job || st.du !== 'down';
  $('stop').disabled = !!st.job || st.du !== 'down';
  $('bye').disabled = !!st.goodbye || st.du === 'down';
  dial();
}

// ── machine ──
async function start() { note('mnote', 'Starting...', true); const r = await post('/api/start'); note('mnote', r.message, r.ok); }
async function bye() {
  if (!confirm('Say goodbye to Du? He will dream and then close.')) return;
  const r = await post('/api/quit'); note('mnote', r.message, r.ok); note('sendnote', r.message, r.ok);
}
$('start').onclick = start;
$('bye').onclick = bye;
$('stop').onclick = async () => {
  if (!confirm('Stop all the local servers?')) return;
  note('mnote', 'Stopping...', true); const r = await post('/api/stop'); note('mnote', r.message, r.ok);
};
$('pw').onclick = () => {
  if (st.du === 'down') { if (confirm('Wake Du? This starts the servers and Du.')) { show(4); start(); } }
  else bye();
};
all('[data-i]').forEach(b => b.onclick = async () => { $('inspect').textContent = (await get('/api/inspect?what=' + b.dataset.i)).text; });
all('[data-l]').forEach(b => b.onclick = async () => { const r = await post('/api/open', {what: b.dataset.l}); note('mnote', r.message, r.ok); });

// ── talk ──
let talkPos = null;
async function talk() {
  const d = await get('/api/talk' + (talkPos == null ? '' : '?pos=' + talkPos));
  talkPos = d.found ? d.pos : null;
  $('talknote').textContent = d.found ? '' : 'No talk log yet. It begins with the first turn of an updated Du.';
  const box = $('talk'), end = atEnd(box);
  for (const r of d.rows) {
    const who = r.who === 'you' ? 'You' : r.who === 'heard' ? '[Heard] ' + (r.name || '') : r.who === 'hand' ? '[Hand]' : r.who === 'companion' ? '[Room]' : (r.name || 'Du');
    const p = el('p', who + ': ' + (r.text || ''), 't' + (r.who === 'you' ? ' you' : r.who === 'du' ? '' : ' dim'));
    if (r.ts) p.title = new Date(r.ts * 1000).toLocaleString();
    box.append(p);
  }
  if (d.rows.length && end) box.scrollTop = box.scrollHeight;
}
$('send').onclick = async () => {
  const text = $('msg').value;
  if (!text.trim()) return;
  $('send').disabled = true; note('sendnote', 'Sent, waiting for him...', true);
  const r = await post('/api/send', {text});
  $('send').disabled = false; note('sendnote', r.message, r.ok);
  if (r.ok && $('msg').value === text) $('msg').value = '';
  $('msg').focus();
};

// ── activity ──
let src = '', pos = null, filter = 'all', last = null;
const wanted = e => filter === 'all' || filter === 'raw' || (filter === 'problems' ? e.problem : e.cat === filter);
function paint(node) {
  const e = node.entry;
  node.textContent = '';
  if (filter === 'raw') node.textContent = e.raw;
  else { if (e.time) node.append(el('span', e.time + ' ' + e.name + ' ', 'dim')); node.append(e.text); }
  node.hidden = !wanted(e);
}
async function activity() {
  const d = await get('/api/activity?src=' + encodeURIComponent(src) + (pos == null ? '' : '&pos=' + pos));
  const feed = $('feed'), box = $('act'), end = atEnd(box);
  if (d.reset) { feed.replaceChildren(); last = null; }
  src = d.src; pos = d.pos; $('src').textContent = src;
  for (const e of d.entries) {
    if (e.cont && last) { last.entry.text += '\n' + e.text; last.entry.raw += '\n' + e.raw; paint(last); continue; }
    last = el('div', null, 'e' + (e.problem ? ' bad' : ''));
    last.entry = e; paint(last); feed.append(last);
  }
  while (feed.childElementCount > 3000) feed.firstElementChild.remove();
  if (d.entries.length && end) box.scrollTop = box.scrollHeight;
}
all('[data-f]').forEach(b => b.onclick = () => {
  filter = b.dataset.f;
  all('[data-f]').forEach(x => x.classList.toggle('on', x === b));
  [...$('feed').children].forEach(paint);
  $('act').scrollTop = $('act').scrollHeight;
});

// ── room ──
let present = false, errand = false, polls = 0;
function setPresent(p) { present = !!p; $('presence').textContent = present ? "I'm away" : "I'm here"; }
async function roomStatus() {
  const r = await post('/api/room', {type: 'status'});
  if (r.unreachable) return;
  setPresent(r.present);
  if (r.errand) note('roomnote', r.errand_line || 'Travis is out.', true);
  else if (errand) note('roomnote', r.last_narration || 'Travis is back.', true);
  errand = !!r.errand;
}
async function room(body) {
  const buttons = all('#actions button, #presence');
  buttons.forEach(b => b.disabled = true); note('roomnote', 'Sending...', true);
  const r = await post('/api/room', body);
  buttons.forEach(b => b.disabled = false);
  note('roomnote', r.narration || (r.ok ? 'Done.' : 'Failed.'), r.ok);
  if (body.type === 'presence' && r.ok) setPresent(r.present);
  if (r.errand) errand = true;
}
$('presence').onclick = () => room({type: 'presence', present: !present});
all('[data-a]').forEach(b => b.onclick = () => room({type: 'action', action: b.dataset.a}));
$('review').onclick = async () => { note('roomnote', 'Sending...', true); const r = await post('/api/room', {type: 'review_bossyboots'}); note('roomnote', r.narration, r.ok); };

// ── map ──
async function drawMap() {
  const c = $('map'), w = c.clientWidth, h = c.clientHeight;
  if (!w || !h) return;
  const d = await get('/api/map?w=' + w + '&h=' + h);
  c.width = w; c.height = h;
  const g = c.getContext('2d');
  g.font = '12px Consolas, monospace'; g.textAlign = 'center';
  g.strokeStyle = '#2c4633'; g.lineWidth = 3; g.setLineDash([4, 3]); g.beginPath();
  d.places.forEach((p, i) => i ? g.lineTo(p.x, p.y) : g.moveTo(p.x, p.y)); g.stroke(); g.setLineDash([]);
  for (const p of d.places) {
    g.lineWidth = 1; g.fillStyle = '#1d2e22'; g.strokeStyle = '#6d8f74';
    g.beginPath(); g.arc(p.x, p.y, p.r, 0, 7); g.fill(); g.stroke();
    g.fillStyle = '#7fa886'; g.fillText(p.label, p.x, p.y + p.r + 13);
    if (p.id === d.du) { g.strokeStyle = g.fillStyle = '#e59a45'; g.lineWidth = 2; g.beginPath(); g.arc(p.x, p.y, Math.max(4, p.r - 4), 0, 7); g.stroke(); g.fillText('Du', p.x, p.y + 4); }
  }
  const [x, y] = d.travis;
  g.strokeStyle = g.fillStyle = '#9cc7ff'; g.lineWidth = 2; g.beginPath(); g.arc(x, y, 7, 0, 7);
  if (d.present) g.fill(); g.stroke(); g.fillText('Travis', x + 26, y - 10);
  $('mapstatus').textContent = d.status;
}
$('map').onclick = async ev => {
  const c = $('map'), b = c.getBoundingClientRect();
  const r = await post('/api/walk', {x: ev.clientX - b.left, y: ev.clientY - b.top, w: c.clientWidth, h: c.clientHeight});
  if (r.narration) note('roomnote', r.narration, r.ok);
  drawMap();
};

// ── switches ──
async function switches() {
  const d = await get('/api/switches');
  const bad = d.rows.filter(r => r.mismatch).length;
  $('swnote').textContent = !d.file_found ? 'No switches file yet (config/du_switches.env).'
    : !d.loaded_found ? 'No record yet of what Du loaded (data/switches_loaded.json).'
    : 'Loaded ' + new Date(d.loaded_ts * 1000).toLocaleString() + (st.du === 'down' ? ' by the last run; Du is down now. ' : '. ') + (bad ? bad + ' differ from the file: restart to load.' : 'All match the file.');
  const head = el('tr'); head.append(el('th', 'switch', 'dim'), el('th', 'file', 'dim'), el('th', 'loaded by Du', 'dim'));
  $('swtab').replaceChildren(head, ...d.rows.sort((a, b) => b.mismatch - a.mismatch).map(r => {
    const tr = el('tr');
    tr.append(el('td', r.name), el('td', r.file == null ? '(not in file)' : r.file),
      el('td', !d.loaded_found ? '?' : r.running == null ? 'NOT LOADED' : r.running, r.mismatch ? 'bad' : 'good'));
    return tr;
  }));
}

// ── letters ──
async function letters() {
  const d = await get('/api/letters');
  const list = $('letters');
  list.replaceChildren(...d.unread.slice().reverse().map(name => {
    const b = el('button', name.replace(/^Letter_(\d{4})(\d\d)(\d\d)_(\d\d)(\d\d)\.md$/, '$1-$2-$3 $4:$5'), 'q');
    b.onclick = async () => {
      const r = await post('/api/letters/open', {name});
      $('lettername').textContent = r.ok ? b.textContent : 'Letter';
      $('letter').textContent = r.ok ? r.text : r.message;
      $('letter').classList.remove('dim');
      if (r.ok) b.classList.add('on');
    };
    const p = el('p'); p.append(b); return p;
  }));
  if (!d.unread.length) list.append(el('p', 'No unread letters.', 'dim'));
}

every(2500, status);
every(1500, talk);
every(1500, activity);
every(2000, async () => { if (ch === 1) { await drawMap(); if (++polls % (errand ? 3 : 8) === 0) await roomStatus(); } });
window.onresize = () => { if (ch === 1) drawMap(); };
