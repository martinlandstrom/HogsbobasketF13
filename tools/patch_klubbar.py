"""Två tillägg: (1) Klubbar: alla möten med samma klubb, oavsett lag, serie eller cup. (2) Välj spelare i matchens poängdiagram.
Kör: python3 tools/patch_klubbar.py (en gång, efter patch_festival.py).
data/handelser.json: seriematchernas händelser ur Profixio, {match-id: 'h210 aF5 ...|...'} per kvart (h/a = hemma/borta, poäng 1-3 eller F, tröjnummer)."""
import json, os, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); P = os.path.join(R, 'index.html')
s = open(P, encoding='utf-8', newline='').read()
if '(patch_klubbar)' in s: sys.exit('redan patchad')
E = json.load(open(os.path.join(R, 'data', 'handelser.json'), encoding='utf-8'))
def b(a, c, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:140]); s = s.replace(a, c)

# ---------- spelare i diagrammet ----------
b("const cur = () => M.find((m) => m.match_id === sel) || last;", "const cur = () => M.find((m) => m.match_id === sel) || last;\n" + r"""// ---- Spelare i diagrammet (patch_klubbar) ----
// PEV: seriematchernas händelser per kvart, h/a = hemma/borta, 1-3 poäng eller F, tröjnummer. Byggs ur data/handelser.json.
const PEV = """ + json.dumps(E, separators=(',', ':')) + r""";
let plSel = null; // {id: match, s: 'h' Högsbo eller 'a' motståndare, nr}
const plVald = (id) => plSel && plSel.id === id ? plSel : null;
function plLigg(m) { // händelser i en seriematch med x-läge som i drawLine (kvart 0 till 4, förlängning i Q4)
  const ev = PEV[m.match_id] || PEV[String(m.match_id).slice(0, -1)]; if (!ev) return null;
  const hs = m.hemma_borta === 'Hemma' ? 'h' : 'a', Q = [[], [], [], []], ut = []; let h = 0, a = 0;
  ev.split('|').forEach((d, q) => Q[Math.min(q, 3)].push(...d.split(' ').filter(Boolean)));
  Q.forEach((L, q) => { const n = L.filter((e) => e[1] !== 'F').length; let i = 0, fr = [];
    const tom = () => { fr.forEach((e, k) => ut.push({...e, x: q + (i + (k + 1) / (fr.length + 1)) / (n + 1)})); fr = []; };
    L.forEach((e) => { const s = e[0] === hs ? 'h' : 'a', nr = e.slice(2);
      if (e[1] === 'F') { fr.push({s, nr, f: 1, q}); return; }
      tom(); i++; if (s === 'h') h += +e[1]; else a += +e[1]; ut.push({s, nr, v: +e[1], q, x: q + i / (n + 1), y: s === 'h' ? h : a}); });
    tom(); });
  return ut;
}
// Markeringar: siffra i cirkel = poäng på lagets linje, F i egen rad under diagrammet = foul
const plMark = (L, s, X, Y, yf, r) => { const c = s === 'h' ? 'var(--red)' : 'var(--opp)', t = (x, y, v, col) => `<text x="${x}" y="${y + r * .47}" text-anchor="middle" style="fill:${col};font-size:${r * 1.35}px;font-weight:700">${v}</text>`;
  return `<line x1="${X(0)}" x2="${X.slut}" y1="${yf}" y2="${yf}" stroke="var(--line)"/>` + L.map((e) => e.f ? `<rect x="${X(e.x) - r * .85}" y="${yf - r * .85}" width="${r * 1.7}" height="${r * 1.7}" rx="2" fill="var(--ink)"/>${t(X(e.x), yf, 'F', 'var(--card)')}` : `<circle cx="${X(e.x)}" cy="${Y(e.y)}" r="${r}" fill="${c}" stroke="var(--card)" stroke-width="1.5"/>${t(X(e.x), Y(e.y), e.v, '#fff')}`).join(''); };
const plText = (L, namn, per, n) => { const g = L.filter((e) => e.v), f = L.length - g.length, p = g.reduce((a, e) => a + e.v, 0), ord = n === 4 ? 'Q' : n === 2 ? 'Halvlek ' : 'Period ';
  const del = [...Array(n).keys()].map((q) => [q, g.filter((e) => e.q === q).reduce((a, e) => a + e.v, 0), L.filter((e) => e.f && e.q === q).length]).filter(([, a, b]) => a || b).map(([q, a, b]) => `${ord}${q + 1}: ${[a ? a + ' p' : '', b ? b + (b === 1 ? ' foul' : ' fouls') : ''].filter(Boolean).join(', ')}`);
  return `<b>${esc(namn)}</b> ${p} poäng, ${f} ${f === 1 ? 'foul' : 'fouls'}. ${del.join(' · ') || 'Inga händelser i loggen.'}`; };
const plVal = (id, H, A, mot) => { const v = plVald(id), o = (s, L) => L.map(([nr, n]) => `<option value="${s}|${esc(nr)}"${v && v.s === s && v.nr === nr ? ' selected' : ''}>${esc(n)}</option>`).join('');
  return `<label class="pick plp">Visa en spelares poäng och fouls<select data-plval="${esc(id)}"><option value="">Ingen spelare vald</option><optgroup label="Högsbo">${o('h', H)}</optgroup><optgroup label="${esc(mot)}">${o('a', A)}</optgroup></select></label>`; };
function plSatt(id, v, skrolla) {
  const [s, nr] = v.split('|'); plSel = v ? {id, s, nr} : null;
  const cup = !$('#v-cup').hidden; if (cup) cupPlRita(); else { drawLine(); plRita(); }
  if (skrolla && v) $(cup ? '#cupch' : '#linecard').scrollIntoView({behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'start'});
}
document.addEventListener('change', (e) => { const t = e.target.closest('[data-plval]'); if (t) { const id = t.dataset.plval; plSatt(id, t.value); const n = [...document.querySelectorAll('[data-plval]')].find((x) => x.dataset.plval === id); if (n) n.focus({preventScroll: true}); } });
document.addEventListener('click', (e) => { const t = e.target.closest('tr[data-pl]'); if (!t) return; const [id, s, nr] = t.dataset.pl.split('|'), v = plVald(id); plSatt(id, v && v.s === s && v.nr === nr ? '' : s + '|' + nr, true); });
const plMarkRad = () => document.querySelectorAll('tr[data-pl]').forEach((t) => { const [id, s, nr] = t.dataset.pl.split('|'), v = plVald(id); t.classList.toggle('on', !!v && v.s === s && v.nr === nr); });
function plRita() { // seriematchens väljare, text och markerade rader
  const m = cur(), pl = D.spelare_match.filter((r) => r.match_id === m.match_id).sort((a, b) => a.nr - b.nr), L = plLigg(m), v = plVald(m.match_id);
  const lista = (h) => pl.filter((r) => !!r.hogsbo === h).map((r) => [String(r.nr), h ? `${r.namn} (nr ${r.nr})` : r.namn]);
  $('#plbox').innerHTML = L ? plVal(m.match_id, lista(true), lista(false), m.motstandare_kort) : '';
  const r = v && pl.find((x) => String(x.nr) === v.nr && !!x.hogsbo === (v.s === 'h'));
  $('#pltxt').hidden = !r; if (r) $('#pltxt').innerHTML = plText(L.filter((e) => e.s === v.s && e.nr === v.nr), v.s === 'h' ? r.namn : `${r.namn}, ${m.motstandare_kort}`, 0, 4);
  $('#plleg').hidden = !!r; $('#plleg2').hidden = !r; plMarkRad();
}""")
b('<div class="card w"><h2>Poängförlopp</h2><p class="note">Ställningen efter varje poäng.', '<div class="card w" id="linecard"><h2>Poängförlopp</h2><p class="note">Ställningen efter varje poäng.')
b('<span><b class="tom">T</b>Timeout</span></div>\n      <div class="ch"><svg id="line"', '<span id="plleg"><b class="tom">T</b>Timeout</span><span id="plleg2" hidden><b class="tom">2</b>Poäng <b class="tom" style="border-radius:2px;margin-left:10px">F</b>Foul</span></div>\n      <div id="plbox"></div><p class="sbtxt" id="pltxt" aria-live="polite" hidden></p>\n      <div class="ch"><svg id="line"')
b("W = svg.clientWidth || 320, H = 260, ml", "W = svg.clientWidth || 320, pv = plVald(cur().match_id), pL = pv && plLigg(cur()), H = pL ? 284 : 260, FB = pL ? 24 : 0, ml")
b("mt = 10, mb = 26;\n  const pts = [{x: 0, h: 0, m: 0}]", "mt = 10, mb = 26 + FB;\n  svg.style.height = H + 'px';\n  const pts = [{x: 0, h: 0, m: 0}]")
b("  D.sviter_alla.filter((r) => r.match_id === mid && r.poang >= BIG).forEach(", "  if (!pL) D.sviter_alla.filter((r) => r.match_id === mid && r.poang >= BIG).forEach(")
b("  tox.forEach((t) => {\n", "  if (!pL) tox.forEach((t) => {\n")
b("  window.__tox = tox;", "  window.__tox = pL ? [] : tox;")
b('''y="${H - 6}" text-anchor="middle">Q${q}</text>`;''', '''y="${H - 6 - FB}" text-anchor="middle">Q${q}</text>`;''')
b('''<path d="${path('m')}" fill="none" stroke="var(--opp)" stroke-width="2.5"/><path d="${path('h')}" fill="none" stroke="var(--red)" stroke-width="3"/>`\n''',
  '''<path d="${path('m')}" fill="none" stroke="var(--opp)" stroke-width="2.5"/><path d="${path('h')}" fill="none" stroke="var(--red)" stroke-width="3"/>`\n    + (pL ? plMark(pL.filter((e) => e.s === pv.s && e.nr === pv.nr), pv.s, Object.assign(X, {slut: W - mr}), Y, H - 10, 8.5) : '')\n''')
b("  if (!$('#v-match').hidden) drawLine();\n", "  if (!$('#v-match').hidden) drawLine();\n  $('#mkl').innerHTML = klLank(m.motstandare);\n")
b("luSort(pl.filter((r) => r.hogsbo), 'th').map((r) => `<tr>", "luSort(pl.filter((r) => r.hogsbo), 'th').map((r) => `<tr data-pl=\"${m.match_id}|h|${esc(r.nr)}\">")
b("luSort(pl.filter((r) => !r.hogsbo), 'tm').map((r) => `<tr>", "luSort(pl.filter((r) => !r.hogsbo), 'tm').map((r) => `<tr data-pl=\"${m.match_id}|a|${esc(r.nr)}\">")
b("<td>${r.p3}</td><td>${r.fouls}</td>${fq(r)}</tr>`).join('');\n}\n", "<td>${r.p3}</td><td>${r.fouls}</td>${fq(r)}</tr>`).join('');\n  plRita();\n}\n")
b('K = kapten. F1 till F4 är fouls per kvart. ', 'K = kapten. F1 till F4 är fouls per kvart. Tryck på en spelare för att se hennes poäng och fouls i diagrammet. ')
b('Motståndarnas spelare visas med tröjnummer. ', 'Motståndarnas spelare visas med tröjnummer. Tryck på en spelare för att se poäng och fouls i diagrammet. ')
b('<p class="meta" id="mmeta"></p>', '<p class="meta" id="mmeta"></p><p class="meta" id="mkl"></p>')
# cupmatcher
b("const P = CUPEV[m.id].split(' | ').map((x) => x.split(' ').filter(Boolean)), S = {h: {}, a: {}}, T = {h: 0, a: 0}, H = [], st = [];", "const P = CUPEV[m.id].split(' | ').map((x) => x.split(' ').filter(Boolean)), S = {h: {}, a: {}}, T = {h: 0, a: 0}, H = [], st = [], fo = [];")
b("if (k === 'F') { r.f++;", "if (k === 'F') { r.f++; fo.push({q, s: sd, nr, f: 1, i: st.filter((y) => y.q === q).length});")
b("else a += +k; st.push({q, h, a}); }", "else a += +k; st.push({q, h, a, s: sd, nr, v: +k}); }")
b("return {H, T, st, rows, sum};", "return {H, T, st, fo, rows, sum};")
b("  const N = Math.max(2, D.H.length);\n", "  const N = Math.max(2, D.H.length), pv = plVald(String(m.id)), mk = [];\n")
b("const x = q + (i + 1) / Math.max(E.length + 1, m.nu && q === Math.min(m.lv.q, 1) ? 24 : 0);", "const ln = Math.max(E.length + 1, m.nu && q === Math.min(m.lv.q, 1) ? 24 : 0), x = q + (i + 1) / ln; if (!i) D.fo.filter((f) => f.q === q).forEach((f, k, F) => { const g = F.filter((z) => z.i === f.i); mk.push({...f, x: q + (f.i + (g.indexOf(f) + 1) / (g.length + 1)) / ln}); }); if (e.v) mk.push({...e, x, y: e.s === 'h' ? e.h : e.a});")
b("  g += tos.map((o) =>", "  if (!pv) g += tos.map((o) =>")
b('return `<svg viewBox="0 0 ${W} ${HH}" role="img" aria-label="Poängförlopp, ', 'return `<svg viewBox="0 0 ${W} ${HH + (pv ? 22 : 0)}" role="img" aria-label="Poängförlopp, ')
b('''<path d="${pa('h')}" fill="none" stroke="var(--red)" stroke-width="3"/></svg>`;''', '''<path d="${pa('h')}" fill="none" stroke="var(--red)" stroke-width="3"/>${pv ? plMark(mk.filter((e) => e.s === pv.s && e.nr === pv.nr), pv.s, Object.assign(X, {slut: W - 8}), Y, HH + 11, 7.5) : ''}</svg>`;''')
b("function cupMatch(c, l, m, li, mi) {\n  const D = cupStat(m),", r"""let cupNu = null;
const cupSpNamn = (l, nr, id) => l.sp[nr + '@' + id] || l.sp[nr] || truppNamn(l, nr) || 'Nr ' + nr;
function cupKurva() {
  const {l, m, D} = cupNu, id = String(m.id), v = plVald(id), lst = (s) => D.rows(s).filter((r) => r.nr !== 'x').sort((a, b) => a.nr - b.nr).map((r) => [r.nr, s === 'h' ? `${cupSpNamn(l, r.nr, m.id)} (nr ${r.nr})` : 'Nr ' + r.nr]);
  const L = v ? D.st.concat(D.fo).filter((e) => e.s === v.s && e.nr === v.nr) : [];
  return `<h2>Poängförlopp</h2><div class="leg"><span><i class="sw-h"></i>Högsbo</span><span><i class="sw-m"></i>${esc(m.mot)}</span>${v ? '<span><b class="tom">2</b>Poäng <b class="tom" style="border-radius:2px;margin-left:10px">F</b>Foul</span>' : D.T.h + D.T.a ? '<span><b class="tom">T</b>Timeout</span>' : ''}</div>${plVal(id, lst('h'), lst('a'), m.mot)}<p class="sbtxt" aria-live="polite"${v ? '' : ' hidden'}>${v ? plText(L, v.s === 'h' ? cupSpNamn(l, v.nr, m.id) : `Nr ${v.nr}, ${m.mot}`, 0, D.H.length) : ''}</p>${cupLinje(m, D)}`;
}
function cupPlRita() { if (cupNu && $('#cupch')) { $('#cupch').innerHTML = cupKurva(); plMarkRad(); } }
function cupMatch(c, l, m, li, mi) {
  const D = cupStat(m); cupNu = {l, m, D}; const""")
b("""<div class="card"><h2>Poängförlopp</h2><div class="leg"><span><i class="sw-h"></i>Högsbo</span><span><i class="sw-m"></i>${esc(m.mot)}</span>${D.T.h + D.T.a ? '<span><b class="tom">T</b>Timeout</span>' : ''}</div>${cupLinje(m, D)}</div>""", """<div class="card" id="cupch">${cupKurva()}</div>""")
b("${D.rows(sd).map((r) => `<tr><td class=\"l\">", "${D.rows(sd).map((r) => `<tr${r.nr === 'x' ? '' : ` data-pl=\"${m.id}|${sd}|${esc(r.nr)}\"${plVald(String(m.id)) && plSel.s === sd && plSel.nr === r.nr ? ' class=\"on\"' : ''}`}><td class=\"l\">")
b("Övriga i laget finns inte i matchloggen.${", "Övriga i laget finns inte i matchloggen. Tryck på en spelare för att se poäng och fouls i diagrammet.${")
b("""· ${m.lv.lage}</span>`}` : ''}</p></div>
    ${m.nu ?""", """· ${m.lv.lage}</span>`}` : ''}</p><p class="meta">${klLank(m.mot)}</p></div>
    ${m.nu ?""")

# ---------- klubbar ----------
b('<button id="t-djup" role="tab" aria-selected="false" data-v="djup">Analys</button>', '<button id="t-djup" role="tab" aria-selected="false" data-v="djup">Analys</button>\n  <button id="t-klubb" role="tab" aria-selected="false" data-v="klubb">Klubbar</button>')
b("['sasong', 'match', 'spelare', 'tabell', 'djup'].forEach(", "['sasong', 'match', 'spelare', 'tabell', 'djup', 'klubb'].forEach(", 2)
b("(b.dataset.v === 'match' ? 'm' + sel : b.dataset.v); }", "(b.dataset.v === 'match' ? 'm' + sel : b.dataset.v); if (b.dataset.v === 'klubb') location.hash = 'klubb'; }")
b("{ location.hash = T + '-' + (b.dataset.v === 'match' ? 'm' + sel : b.dataset.v); if (b.dataset.v === 'klubb') location.hash = 'klubb'; }", "{ location.hash = b.dataset.v === 'klubb' ? 'klubb' : T + '-' + (b.dataset.v === 'match' ? 'm' + sel : b.dataset.v); }")
b("(cup || la || ledCup) && M", "(cup || la || ledCup || t0 === 'klubb') && M")
b("  else curView = ['match', 'spelare', 'tabell', 'djup'].includes(v0) ? v0 : 'sasong';\n  view(curView); ledCupVisa();", "  else curView = t0 === 'klubb' ? 'klubb' : ['match', 'spelare', 'tabell', 'djup'].includes(v0) ? v0 : 'sasong';\n  view(curView); ledCupVisa(); if (curView === 'klubb') klVisa(location.hash.slice(7));")
b("curView !== 'cup' && curView !== 'spelare')) return;", "!['cup', 'spelare', 'klubb'].includes(curView))) return;")
b("(curView === 'cup' || curView === 'spelare' ? 'sasong' : curView)", "(['cup', 'spelare', 'klubb'].includes(curView) ? 'sasong' : curView)")
b('<p class="note" id="saknas"', '''<section id="v-klubb" hidden>
  <style>tr[data-pl]{cursor:pointer}tr[data-pl].on td{background:light-dark(#fde8e8,#3a1517)}.plp{margin:4px 0 10px;font-size:15px}.klk{display:inline-block;color:var(--red);font-weight:700;text-decoration:none;padding:8px 0;min-height:40px}
  #kl svg{display:block;width:100%;height:auto}#kl svg text{font-size:10px;fill:var(--mut)}#kl tr[data-kl]{cursor:pointer}#kl .cupm{grid-template-columns:minmax(0,1fr) auto auto}.klc{border-color:var(--line)!important;color:var(--mut)}
  .lg.sv{background:var(--ink);border-color:var(--ink);color:var(--card)}.lg.f13{background:#1862c6;border-color:#1862c6;color:#fff}#linecard,#cupch{scroll-margin-top:60px}.lg.ov{background:var(--opp);border-color:var(--opp);color:light-dark(#141416,#fff)}#kl .leg i{border:1px solid var(--line)}
  @media(max-width:600px){nav.tabs [role=tablist] button{font-size:14px}}</style>
  <div id="kl"></div></section>
<p class="note" id="saknas"''')
b("let curView = 'sasong';\n", "let curView = 'sasong';\n" + r"""// ---- Klubbar (patch_klubbar): alla möten med samma klubb, räknas live ur seriedatan och cuperna ----
const KLUBB = [['Marbo'], ['Kungsbacka'], ['Kvarnby'], ['Eastside'], ['Alvik'], ['Skuru'], ['Borås', /borås/i], ['Partille'], ['Pirates'], ['Ytterby'], ['Stenungsund'], ['Cross Over', /cross ?over/i], ['S:t Helena', /helena/i], ['Varberg'], ['Malbas'], ['Danderyd'], ['Växjö Ravens', /växjö/i], ['Alvesta Tigers', /alvesta/i], ['BK Lund', /klubben lund|bk lund/i], ['BK Amager', /amager/i], ['Spånga'], ['Team 4Q', /4q/i], ['Fryshuset'], ['Brahe'], ['Hammarkullen'], ['Gota', /^gota/i], ['Lundby'], ['Lindome'], ['Länghem'], ['Lommedalen'], ['Langhus Lions', /langhus/i], ['Täby'], ['Hässelby'], ['Lidingö'], ['Blackeberg'], ['SISU'], ['BASS Berlin', /bass berlin/i], ['Aabyhøj'], ['Stevnsgade'], ['Duvbo'], ['BF Gators', /gators/i], ['Lobas'], ['BK50'], ['Falcon'], ['Rostock Seawolves', /rostock/i], ['Virum Vipers', /virum/i]];
const klNamn = (mot) => /^Högsbo/i.test(mot) ? '' : (KLUBB.find(([n, r]) => (r || new RegExp(n, 'i')).test(mot)) || [mot.replace(/ (Basket\w*|F\d\d|BK)(?= |$)/g, '').trim() || mot])[0];
const klSlug = (n) => n.toLowerCase().replace(/[åäæ]/g, 'a').replace(/[öø]/g, 'o').replace(/[^a-z0-9]+/g, '');
const KLF = {'Röd': ['r', 'var(--red)'], 'Vit': ['v', 'var(--card)'], 'Svart': ['sv', 'var(--ink)'], 'F13': ['f13', '#1862c6']}, klFarg = (l) => KLF[l] || ['ov', 'var(--opp)'];
function klMatcher() {
  const L = [], sea = (d) => { const y = +d.slice(0, 4) - (+d.slice(5, 7) < 8 ? 1 : 0); return `${y}/${String(y + 1).slice(2)}`; };
  SEASONS.forEach((s) => s[1].forEach(([k, n]) => ALL[k].matcher.forEach((m) => L.push({d: m.datum, t: m.tid, lag: n.split(' ')[0], mot: m.motstandare, h: m.hogsbo, o: m.mot, typ: 'serie', var: `${m.hemma_borta}, ${m.serie || ALL[k].serie}`, url: `#${k}-m${m.match_id}`}))));
  Object.values(CUPS).forEach((cp) => cp.ar.forEach((c) => c.lag.forEach((l) => { const x = cupKort(l), lag = /^\d/.test(x) ? 'Lag ' + x : x === 'Högsbo' ? 'F13' : x[0].toUpperCase() + x.slice(1);
    l.m.forEach((m) => { if (m.h != null) L.push({d: m.d, t: m.t, lag, mot: m.mot, h: m.h, o: m.o, typ: 'cup', var: `${cp.namn}, ${arSlut(m) ? 'slutspel' : 'gruppspel'}`, url: m.url}); }); })));
  return L.map((m) => ({...m, k: klNamn(m.mot), s: sea(m.d), x: m.h - m.o})).filter((m) => m.k).sort((a, b) => (a.d + a.t).localeCompare(b.d + b.t));
}
const klLank = (mot) => { const k = klNamn(mot); if (!k) return ''; const n = klMatcher().filter((m) => m.k === k).length; return n > 1 ? `<a class="klk" href="#klubb-${klSlug(k)}">Alla möten med ${esc(k)} (${n}) ›</a>` : ''; };
const klSum = (L) => { const n = L.length, g = L.reduce((a, m) => a + m.h, 0), i = L.reduce((a, m) => a + m.o, 0), v = L.filter((m) => m.x > 0).length, f = L.filter((m) => m.x < 0).length; return {n, v, f, g, i, sn: n ? r1((g - i) / n) : 0}; };
const klS = {typ: '', k: 'n', d: -1};
const klCls = (v) => v > 0 ? 'pos' : v < 0 ? 'neg' : '';
function klStaplar(L, k) { // en stapel per match i tidsordning, höjd = poängskillnad, streckad linje = säsongens snitt (minst 3 matcher)
  const W = Math.max(340, L.length * 24 + 40), H = 210, l = 28, mx = Math.max(10, ...L.map((m) => Math.abs(m.x))), up = Math.max(0, ...L.map((m) => m.x)), ner = Math.max(0, ...L.map((m) => -m.x)), t = 26, bt = 16, sk = (H - t - bt) / Math.max(12, up + ner), noll = t + up * sk;
  const bw = (W - l - 4) / L.length, sv = [...new Set(L.map((m) => m.s))]; let g = `<line x1="${l}" x2="${W}" y1="${noll}" y2="${noll}" stroke="var(--mut)"/><text x="${l - 5}" y="${noll + 3}" text-anchor="end">0</text>`, a = 0;
  sv.forEach((s, j) => { const M2 = L.filter((m) => m.s === s), x0 = l + a * bw, x1 = x0 + M2.length * bw; a += M2.length;
    if (j) g += `<line x1="${x0}" x2="${x0}" y1="6" y2="${H}" stroke="var(--line)" stroke-width="1.5"/>`;
    g += `<text x="${(x0 + x1) / 2}" y="12" text-anchor="middle" style="font-weight:700">${M2.length * bw < 38 ? s.slice(2) : s}</text>`;
    M2.forEach((m, i) => { const h = Math.max(2, Math.abs(m.x) * sk), w = Math.min(24, bw * .68), x = x0 + (i + .5) * bw, y = m.x > 0 ? noll - h : noll, ti = `${m.d}: ${m.lag} mot ${m.mot} ${m.h}–${m.o}`;
      const st = `<rect x="${x - w / 2}" y="${y}" width="${w}" height="${h}" rx="2" fill="${klFarg(m.lag)[1]}" stroke="${m.lag === 'Vit' ? 'var(--red)' : 'none'}" stroke-width="1.5"><title>${esc(ti)}</title></rect><text x="${x}" y="${m.x > 0 ? y - 4 : y + h + 10}" text-anchor="middle">${m.x > 0 ? '+' : m.x < 0 ? '−' : ''}${Math.abs(m.x)}</text>`;
      g += m.url ? `<a href="${m.url}" aria-label="${esc(ti)}">${st}</a>` : st; });
    if (M2.length > 2) { const y = noll - klSum(M2).sn * sk; g += `<line x1="${x0 + 3}" x2="${x1 - 3}" y1="${y}" y2="${y}" stroke="var(--ok)" stroke-width="2.5" stroke-dasharray="6 4"/>`; } });
  return `<div class="scroll"><svg viewBox="0 0 ${W} ${H + 4}" style="min-width:${L.length > 16 ? W : 0}px" role="img" aria-label="Poängskillnad i alla möten med ${esc(k)}, i tidsordning">${g}</svg></div>`;
}
function klVisa(slug) {
  $('#teamp').hidden = true; $('#cupp').hidden = false; $('#cupp').textContent = 'Klubbar vi mött · alla lag, serier och cuper'; $('#tname').textContent = 'Högsbo Basket F13'; $('.sw').style.display = 'none'; $('#srcp').hidden = true;
  document.querySelectorAll('#sea button[data-s]').forEach((x) => x.setAttribute('aria-pressed', false));
  const alla = klMatcher(), L0 = alla.filter((m) => klSlug(m.k) === slug), kalla = '<p class="note" style="margin-top:20px">Källa: Profixio, Lundaspelen och Göteborg Basketball Festival. Matcher mellan Högsbos egna lag är inte med.</p>';
  const val = `<div class="cupv" role="group" aria-label="Välj matcher" style="max-width:420px;margin:0 0 14px">${[['', 'Alla'], ['serie', 'Serie'], ['cup', 'Cup']].map(([v, t]) => `<button data-klt="${v}" aria-pressed="${v === klS.typ}">${t}</button>`).join('')}</div>`, filt = (X) => X.filter((m) => !klS.typ || m.typ === klS.typ);
  if (!L0.length) {
    document.title = 'Klubbar vi mött, Högsbo Basket F13';
    const G = {}; filt(alla).forEach((m) => { (G[m.k] = G[m.k] || []).push(m); });
    const rows = Object.entries(G).map(([k, X]) => ({k, ...klSum(X)})).sort((a, b) => klS.k === 'k' ? klS.d * a.k.localeCompare(b.k, 'sv') : klS.d * (a[klS.k] - b[klS.k]) || b.n - a.n || a.k.localeCompare(b.k, 'sv'));
    const th = [['k', 'Klubb'], ['n', 'M'], ['v', 'V'], ['f', 'F'], ['sn', 'Snitt']];
    $('#kl').innerHTML = `<p class="lead"><b>${rows.length}</b> klubbar vi mött</p><p class="sub">Alla våra lag ihop sedan hösten 2024. Tryck på en klubb för att se alla möten.</p>${val}<div class="card"><div class="scroll"><table class="sticky"><thead><tr>${th.map(([k, t]) => `<th${k === 'k' ? ' class="l"' : ''} data-kls="${k}"${k === klS.k ? ` aria-sort="${klS.d > 0 ? 'ascending' : 'descending'}"` : ''}><button>${t}</button></th>`).join('')}</tr></thead><tbody>${rows.map((r) => `<tr data-kl="${klSlug(r.k)}"><td class="l"><a href="#klubb-${klSlug(r.k)}" style="color:inherit;font-weight:700;text-decoration:none">${esc(r.k)}</a></td><td>${r.n}</td><td>${r.v}</td><td>${r.f}</td><td class="s ${klCls(r.sn)}">${esc(sgn(r.sn))}</td></tr>`).join('')}</tbody></table></div><p class="note" style="margin-top:8px">Snitt är poängskillnaden per match. Klubbens lag räknas ihop, till exempel Kvarnby Grön och Gul.</p></div>${kalla}`;
    return;
  }
  const k = L0[0].k, bada = new Set(L0.map((m) => m.typ)).size > 1; if (!bada) klS.typ = ''; const L = filt(L0), T0 = klSum(L); document.title = `Alla möten med ${k}, Högsbo Basket F13`;
  const rad = (n, X, c) => { const z = klSum(X); return `<tr class="${c || ''}"><td class="l">${n}</td><td>${z.n}</td><td>${z.v}</td><td>${z.f}</td><td>${z.g}</td><td>${z.i}</td><td class="s ${klCls(z.sn)}">${esc(sgn(z.sn))}</td></tr>`; };
  const ord = ['Röd', 'Vit', 'Svart', 'F13', 'Region'], lagen = [...new Set(L.map((m) => m.lag))].sort((a, b) => (ord.indexOf(a) + 9) % 9 - (ord.indexOf(b) + 9) % 9 || a.localeCompare(b)), sv = [...new Set(L.map((m) => m.s))];
  const pil = (i) => { if (!i) return ''; const a = L.filter((m) => m.s === sv[i - 1]), c = L.filter((m) => m.s === sv[i]); if (a.length < 3 || c.length < 3) return ''; const z = r1(klSum(c).sn - klSum(a).sn); return Math.abs(z) < 3 ? '<br><small style="color:var(--mut)">● ungefär som förut</small>' : `<br><small class="${z > 0 ? 'pos' : 'neg'}">${z > 0 ? '▲' : '▼'} ${esc(sgn(z))}</small>`; };
  const hd = (t) => `<thead><tr><th class="l">${t}</th><th>M</th><th>V</th><th>F</th><th>Gjorda</th><th>Insl.</th><th>Snitt</th></tr></thead>`;
  const bast = L.slice().sort((a, b) => b.x - a.x)[0], trend = sv.some((s, i) => pil(i));
  $('#kl').innerHTML = `<p class="lead">Mot <b>${esc(k)}</b></p><p class="sub">${T0.v} ${T0.v === 1 ? 'vinst' : 'vinster'} och ${T0.f} ${T0.f === 1 ? 'förlust' : 'förluster'} på ${T0.n} ${T0.n === 1 ? 'match' : 'matcher'}.${bast.x > 0 ? ` Största segern: ${bast.h}–${bast.o}.` : T0.n > 1 && T0.f === T0.n ? ` Närmast vinst: ${bast.h}–${bast.o}.` : ''}</p>${bada ? val : ''}
    <div class="grid"><div class="card"><h2>Vår tabell mot ${esc(k)}</h2><div class="scroll"><table class="sticky tt">${hd('Lag')}<tbody>${lagen.length > 1 ? rad('Alla lag', L, 'me') : ''}${lagen.map((g) => rad(`<span class="lg ${klFarg(g)[0]}">${esc(g)}</span>`, L.filter((m) => m.lag === g))).join('')}</tbody></table></div><p class="note" style="margin-top:8px">Snitt är poängskillnaden per match.</p></div>
    <div class="card"><h2>Per säsong</h2><div class="scroll"><table class="sticky tt">${hd('Säsong')}<tbody>${sv.map((s, i) => rad(s + pil(i), L.filter((m) => m.s === s))).reverse().join('')}</tbody></table></div><p class="note" style="margin-top:8px">${trend ? 'Pilen jämför snittet med säsongen före. ' : 'För få matcher för en trendpil. '}Den visas bara när båda säsongerna har minst tre matcher.</p></div>
    ${L.length > 1 ? `<div class="card w"><h2>Match för match</h2><p class="note">Poängskillnad i tidsordning, uppåt är vinst och nedåt förlust. Streckad grön linje är säsongens snitt, från tre matcher. Olika lag möts på olika nivå, så jämför helst staplar i samma färg. Tryck på en stapel för att öppna matchen.</p><div class="leg">${lagen.map((g) => `<span><i style="background:${klFarg(g)[1]}${g === 'Vit' ? ';border-color:var(--red)' : ''}"></i>${esc(g)}</span>`).join('')}</div>${klStaplar(L, k)}</div>` : ''}
    <div class="card w"><h2>Alla matcher</h2>${L.slice().reverse().map((m) => `<${m.url ? `a href="${m.url}"` : 'div'} class="cupm"><span><span class="lg ${klFarg(m.lag)[0]}">${esc(m.lag)}</span> ${m.typ === 'cup' ? '<span class="lg klc">Cup</span> ' : ''}${esc(m.mot)}<small>${esc(new Date(m.d + 'T12:00').toLocaleDateString('sv-SE', {day: 'numeric', month: 'short', year: 'numeric'}))} · ${esc(m.var)}</small></span><b class="${klCls(m.x)}">${m.h}–${m.o}</b>${m.url ? '<i>›</i></a>' : '<i></i></div>'}`).join('')}</div></div>
    <a class="cupbk" style="margin-top:12px" href="#klubb">← Alla klubbar</a>${kalla}`;
}
$('#kl').addEventListener('click', (e) => {
  const t = e.target.closest('[data-klt]'), h = e.target.closest('[data-kls]'), r = e.target.closest('tr[data-kl]');
  if (t) { klS.typ = t.dataset.klt; klVisa(location.hash.slice(7)); $('#kl [data-klt][aria-pressed=true]').focus({preventScroll: true}); }
  else if (h) { const k = h.dataset.kls; if (klS.k === k) klS.d *= -1; else { klS.k = k; klS.d = k === 'k' ? 1 : -1; } klVisa(''); $(`#kl [data-kls="${k}"] button`).focus({preventScroll: true}); }
  else if (r && !e.target.closest('a')) location.hash = 'klubb-' + r.dataset.kl;
});
""")
open(P, 'w', encoding='utf-8', newline='').write(s); print('klart')
