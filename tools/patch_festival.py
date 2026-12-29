"""Göteborg Basketball Festival som egen meny (samma sidor som Lundaspelen) och cupernas spelarstatistik under Ledare.
Kör: python3 tools/patch_festival.py  (en gång, känner igen sig själv). Datan: data/festival.json.
Spelarstatistiken räknas ur matchloggarna i webbläsaren och blandas aldrig med säsongernas sammanställningar."""
import json, os, re, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); P = os.path.join(R, 'index.html')
s = open(P, encoding='utf-8', newline='').read()
if '(patch_festival)' in s: sys.exit('redan patchad')
F = json.load(open(os.path.join(R, 'data', 'festival.json'), encoding='utf-8'))
j = lambda x: json.dumps(x, ensure_ascii=False, separators=(',', ':'))
def b(a, c, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:120]); s = s.replace(a, c)

# --- data och cupregister ---
b("CUP.forEach((c) => c.lag.forEach(", """// ---- Göteborg Basketball Festival (patch_festival) ----
const FEST = """ + j(F['ar']) + """;
const FESTEV = """ + j(F['ev']) + """;
Object.assign(CUPEV, FESTEV);
const CUPS = {lundaspelen: {namn: 'Lundaspelen', nar: 'Lund, 2–5 januari', ar: CUP}, basketfestivalen: {namn: 'Basketfestivalen', nar: 'Göteborg, Kristi himmelsfärdshelgen', ar: FEST}};
Object.entries(CUPS).forEach(([k, x]) => x.ar.forEach((c) => { c.cup = k; }));
let curCup = 'lundaspelen';
CUP.concat(FEST).forEach((c) => c.lag.forEach(""")
b("url: CUPEV[id] ? `#lundaspelen-${c.ar}-", "url: CUPEV[id] ? `#${c.cup}-${c.ar}-")
# valt lag sparas per cup och år
b("if (!(c.ar in cupVal)) { let v = ''; try { v = localStorage.getItem('lundaspelen-lag-' + c.ar) || ''; } catch (e) {} cupVal[c.ar] = v; } return c.lag.find((l) => l.n === cupVal[c.ar]) || null;",
  "const k = c.cup + '-lag-' + c.ar; if (!(k in cupVal)) { let v = ''; try { v = localStorage.getItem(k) || ''; } catch (e) {} cupVal[k] = v; } return c.lag.find((l) => l.n === cupVal[k]) || null;")
b("const c = CUP.find((x) => String(x.ar) === location.hash.split('-')[1]) || CUP[0], id = b.parentNode.id",
  "const A = CUPS[curCup].ar, c = A.find((x) => String(x.ar) === location.hash.split('-')[1]) || A[0], id = b.parentNode.id")
b("cupVal[c.ar] = b.dataset.cupl; try { localStorage.setItem('lundaspelen-lag-' + c.ar, b.dataset.cupl); } catch (x) {}\n  showCup(['lundaspelen', String(c.ar)]);",
  "const vk = c.cup + '-lag-' + c.ar; cupVal[vk] = b.dataset.cupl; try { localStorage.setItem(vk, b.dataset.cupl); } catch (x) {}\n  showCup([c.cup, String(c.ar)]);")
# --- perioder: 2 halvlekar, eller 6 perioder i Easy Basket ---
b("  [0, 1].forEach((q) => { const E = D.st", "  const N = Math.max(2, D.H.length);\n  D.H.forEach((_, q) => { const E = D.st")
b("if (!m.nu) pts.push({...pts[pts.length - 1], x: 2});", "if (!m.nu) pts.push({...pts[pts.length - 1], x: N});")
b("X = (x) => l + x / 2 * (W - l - 8)", "X = (x) => l + x / N * (W - l - 8)")
b("""  g += `<line x1="${X(1)}" x2="${X(1)}" y1="${t}" y2="${HH - b}" stroke="var(--mut)" stroke-dasharray="3 3"/><text x="${X(.5)}" y="${HH - 5}" text-anchor="middle">Halvlek 1</text><text x="${X(1.5)}" y="${HH - 5}" text-anchor="middle">Halvlek 2</text>`;""",
  """  for (let q = 0; q < N; q++) g += `${q ? `<line x1="${X(q)}" x2="${X(q)}" y1="${t}" y2="${HH - b}" stroke="var(--mut)" stroke-dasharray="3 3"/>` : ''}<text x="${X(q + .5)}" y="${HH - 5}" text-anchor="middle">${N === 2 ? 'Halvlek' : 'Period'} ${q + 1}</text>`;""")
b("${rad('Halvlek 1', ...D.H[0])}${rad('Halvlek 2', ...D.H[1])}", "${D.H.map((x, q) => rad(`${D.H.length > 2 ? 'Period' : 'Halvlek'} ${q + 1}`, ...x)).join('')}")
b('href="#lundaspelen-${c.ar}-${li + 1}">← ${esc(l.n)}', 'href="#${c.cup}-${c.ar}-${li + 1}">← ${esc(l.n)}')
# --- cupsidan ---
b("function showCup([, y, nr, mn]) {\n  const kar = y === 'karta', sch = y === 'schema', c = CUP.find((x) => String(x.ar) === y) || CUP[0], l = c.lag[nr - 1];",
  "function showCup([cn, y, nr, mn]) {\n  curCup = CUPS[cn] ? cn : 'lundaspelen'; const cp = CUPS[curCup], lund = curCup === 'lundaspelen';\n  const kar = lund && y === 'karta', sch = lund && y === 'schema', c = cp.ar.find((x) => String(x.ar) === y) || cp.ar[0], l = c.lag[nr - 1];")
b("$('#tname').textContent = l ? l.n : 'Lundaspelen';", "$('#tname').textContent = l ? l.n : cp.namn;")
b("`Lundaspelen ${c.ar} · ${c.klass} · ${l ? l.g : 'Lund, 2–5 januari'}`", "`${cp.namn} ${c.ar} · ${c.klass} · ${l ? l.g : c.nar || cp.nar}`")
b("`${l ? l.n : 'Högsbo Basket F13'}, Lundaspelen ${c.ar}`", "`${l ? l.n : 'Högsbo Basket F13'}, ${cp.namn} ${c.ar}`")
b("$('#cupy').innerHTML = `<a href=\"#lundaspelen-schema\"", "$('#cupy').innerHTML = (lund ? `<a href=\"#lundaspelen-schema\"")
b(""">Karta</a>` + CUP.map((x) => `<a href="#lundaspelen-${x.ar}\"""", """>Karta</a>` : '') + cp.ar.map((x) => `<a href="#${curCup}-${x.ar}\"""")
b("`${l.n} mot ${mt.mot}, Lundaspelen ${c.ar}`", "`${l.n} mot ${mt.mot}, ${cp.namn} ${c.ar}`")
b('href="#lundaspelen-${c.ar}">← Alla lag', 'href="#${c.cup}-${c.ar}">← Alla lag')
b('class="card cupc" href="#lundaspelen-${c.ar}-${k + 1}"', 'class="card cupc" href="#${c.cup}-${c.ar}-${k + 1}"')
b("$('#srcc').hidden = !on; $('nav.tabs').hidden = on;\n  $('#t-cup').setAttribute('aria-pressed', on);",
  "$('#srcc').hidden = !on || curCup !== 'lundaspelen'; $('#srcf').hidden = !on || curCup === 'lundaspelen'; $('nav.tabs').hidden = on;\n  document.querySelectorAll('#sea button[data-cup]').forEach((b) => b.setAttribute('aria-pressed', on && b.dataset.cup === curCup));")
b('<span id="tidst"></span></p>', '<span id="tidst"></span></p><p id="srcf" class="sub" style="font-size:14px;margin-top:20px" hidden>Källa: Göteborg Basketball Festivals resultat och matchloggar. Hämtade 29 dec 2026.</p>')
b('<button id="t-cup" aria-pressed="false">Lundaspelen</button>', '<button id="t-cup" data-cup="lundaspelen" aria-pressed="false">Lundaspelen</button><button id="t-fest" data-cup="basketfestivalen" aria-pressed="false">Basketfestivalen</button>')
b("if (e.target.closest('#t-cup')) location.hash = 'lundaspelen-' + CUP[0].ar;", "const b = e.target.closest('button[data-cup]'); if (b) location.hash = b.dataset.cup + '-' + CUPS[b.dataset.cup].ar[0].ar;")
b("curView === 'cup' ? !/^#lundaspelen-20(25|26)/.test(location.hash)", "curView === 'cup' ? curCup === 'lundaspelen' && !/^#lundaspelen-20(25|26)/.test(location.hash)")
# --- adresser ---
b("const cup = t0 === 'lundaspelen', la =", "const cup = !!CUPS[t0] && v0 !== 'spelare', la =")
b("  const t = ALL[t0] ? t0 : (cup || la) && M", "  ledCup = CUPS[t0] && v0 === 'spelare' ? t0 : '';\n  const t = ALL[t0] ? t0 : (cup || la || ledCup) && M")
b("liveTick(); if (Date.now() - tidSen > 6e4) tidTick(); return; }", "if (t0 !== 'lundaspelen') return; liveTick(); if (Date.now() - tidSen > 6e4) tidTick(); return; }")
b("  view(curView);\n  puffRita();", "  view(curView); ledCupVisa();\n  puffRita();")
# --- Ledare ---
b('''aria-selected="${ledAll}">Alla</button>`''', '''aria-selected="${ledAll && !ledCup}">Alla</button>`''')
b('''aria-selected="${!ledAll && x === S}">${esc(x[0])}</button>`).join('');''', '''aria-selected="${!ledAll && !ledCup && x === S}">${esc(x[0])}</button>`).join('') + Object.entries(CUPS).map(([k, x]) => `<button data-ls="${k}" aria-selected="${ledCup === k}">${esc(x.namn)}</button>`).join('');''')
b("$('#ledbody').hidden = false; renderSpelare(); renderSpd();", "$('#ledbody').hidden = false; renderSpelare(); renderSpd(); renderLedCup();")
b("if (el) el.innerHTML = ''; }); $('#spd').hidden = true;", "if (el) el.innerHTML = ''; }); $('#spd').hidden = true; $('#ledcup').innerHTML = '';")
b('  <div id="ledbody" hidden>\n', '''  <style>#ledbody.cup>:not(#ledcup):not(:last-child){display:none!important}#ledsea{flex-wrap:wrap}@media(max-width:600px){#sea button{padding-left:9px;padding-right:9px}}</style>
  <div id="ledbody" hidden>
  <div id="ledcup"></div>
''')
b("let curView = 'sasong';\n", """let curView = 'sasong';
// ---- Ledare: cupernas spelarstatistik (patch_festival), helt skild från säsongerna ----
let ledCup = ''; const lcS = {ar: {}, k: 'poang', d: -1, namn: ''};
const lcNamn = (l, nr, id) => l.sp[nr + '@' + id] || l.sp[nr] || truppNamn(l, nr);
const lcAr = (cp) => cp.ar.filter((c) => c.lag.some((l) => l.m.some((m) => m.h != null && CUPEV[m.id])));
function lcData(ars) {
  const P = {}; let n = 0, utan = 0;
  ars.forEach((c) => c.lag.forEach((l) => l.m.forEach((m) => {
    if (m.h == null) return; n++; if (!CUPEV[m.id]) { utan++; return; }
    cupStat(m).rows('h').forEach((r) => {
      const kort = cupKort(l), lag = /^\\d/.test(kort) ? 'Lag ' + kort : kort[0].toUpperCase() + kort.slice(1);
      const namn = lcNamn(l, r.nr, m.id) || `${r.nr === 'x' ? 'Utan nummer' : 'Nr ' + r.nr} (${lag} ${c.ar})`;
      const p = P[namn] = P[namn] || {namn, matcher: 0, poang: 0, p1: 0, p2: 0, p3: 0, fouls: 0, basta: 0, lag: {}, g: []};
      p.matcher++; p.poang += r.p; p.p1 += r[1]; p.p2 += r[2]; p.p3 += r[3]; p.fouls += r.f; p.basta = Math.max(p.basta, r.p);
      const k = c.ar + '|' + lag; p.lag[k] = (p.lag[k] || 0) + 1; p.g.push({c, lag, m, r});
    });
  })));
  return {rows: Object.values(P), n, utan};
}
const lcMark = (k, n, alla) => { const [ar, lag] = k.split('|'); return `<span class="lg ${{Röd: 'r', Vit: 'v'}[lag] || 're'}">${alla ? `${ar} ` : ''}${esc(lag)}${n ? ' ' + n : ''}</span>`; };
function renderLedCup() {
  if (!ledOpen || !ledCup) return;
  const cp = CUPS[ledCup], A = lcAr(cp); if (!(ledCup in lcS.ar)) lcS.ar[ledCup] = String(A[0].ar);
  const v = lcS.ar[ledCup], alla = v === '', D = lcData(A.filter((c) => alla || String(c.ar) === v)), K = lcS.k;
  const rows = D.rows.sort((a, b) => K === 'namn' ? lcS.d * a.namn.localeCompare(b.namn, 'sv') : (lcS.d * (a[K] - b[K]) || b.poang - a.poang || a.namn.localeCompare(b.namn, 'sv')));
  const top = rows.slice().sort((a, b) => b.poang - a.poang)[0], bs = rows.slice().sort((a, b) => b.basta - a.basta)[0], p = rows.find((r) => r.namn === lcS.namn);
  const th = [['namn', 'Spelare'], ['poang', 'Poäng'], ['matcher', 'Matcher*'], ['p1', '1p'], ['p2', '2p'], ['p3', '3p'], ['fouls', 'Fouls'], ['basta', 'Bästa'], ['', 'Lag']];
  const kort = !p ? '' : `<div class="card" id="lcp" style="margin-top:16px"><h2>${esc(p.namn)}</h2><p class="note">${p.poang} poäng och ${p.fouls} fouls i ${esc(cp.namn)}${alla ? '' : ' ' + v}. ${Object.entries(p.lag).map(([k, n]) => lcMark(k, n, alla)).join(' ')}</p>
    <div class="scroll"><table class="sticky"><thead><tr><th class="l">Match</th><th class="l">Lag</th><th>Res</th><th>Poäng</th><th>1p</th><th>2p</th><th>3p</th><th>Fouls</th></tr></thead><tbody>${p.g.slice().sort((a, b) => (b.m.d + b.m.t).localeCompare(a.m.d + a.m.t)).map(({c, lag, m, r}) => `<tr><td class="l">${esc(m.mot)}<br><small style="color:var(--mut)">${esc(new Date(m.d + 'T12:00').toLocaleDateString('sv-SE', {day: 'numeric', month: 'short', year: 'numeric'}))}, ${arSlut(m) ? 'slutspel' : 'gruppspel'}</small></td><td class="l">${lcMark(c.ar + '|' + lag, 0, false)}</td><td class="${m.h > m.o ? 'pos' : m.h < m.o ? 'neg' : ''}">${m.h}–${m.o}</td><td class="s">${r.p}</td><td>${r[1]}</td><td>${r[2]}</td><td>${r[3]}</td><td>${r.f}</td></tr>`).join('')}</tbody></table></div></div>`;
  $('#ledcup').innerHTML = `<p class="lead"><b>${rows.length}</b> spelare i ${esc(cp.namn)}${alla ? ', alla år' : ' ' + v}</p>
    <p class="sub">${D.n} matcher.${top ? ` Flest poäng: ${esc(top.namn)} (${top.poang}). Bästa enskilda match: ${esc(bs.namn)} (${bs.basta} poäng).` : ''}</p>
    <div class="cupv" role="group" aria-label="Välj år" style="max-width:420px;margin-bottom:14px">${[['', 'Alla år']].concat(A.map((c) => [String(c.ar), c.ar])).map(([k, t]) => `<button data-lcar="${k}" aria-pressed="${k === v}">${t}</button>`).join('')}</div>
    <div class="card"><h2>Spelarstatistik</h2><p class="note">Bara ${esc(cp.namn)}, räknas inte in i säsongernas statistik. Tryck på en rubrik för att sortera och på en spelare för att se hennes matcher.</p>
    <div class="scroll"><table class="sticky"><thead><tr>${th.map(([k, t]) => k ? `<th${k === 'namn' ? ' class="l"' : ''} data-lck="${k}"${k === K ? ` aria-sort="${lcS.d > 0 ? 'ascending' : 'descending'}"` : ''}><button>${t}</button></th>` : `<th class="l">${t}</th>`).join('')}</tr></thead><tbody>${rows.map((r) => `<tr data-lcp="${esc(r.namn)}" class="${r === p ? 'on' : ''}" style="cursor:pointer"><td class="l">${esc(r.namn)}</td><td class="s">${r.poang}</td><td>${r.matcher}</td><td>${r.p1}</td><td>${r.p2}</td><td>${r.p3}</td><td>${r.fouls}</td><td>${r.basta}</td><td class="l">${Object.entries(r.lag).map(([k, n]) => lcMark(k, n, alla)).join(' ')}</td></tr>`).join('')}</tbody></table></div>
    <p class="note" style="margin-top:8px">* Matcher där spelaren gjort poäng eller fått en foul. Cupens matchlogg har ingen laguppställning, så den som spelat utan poäng och foul syns inte, och därför visas inget snitt per match.${D.utan ? ` ${D.utan} av matcherna saknar spelare i loggen.` : ''}</p></div>${kort}`;
}
function ledCupVisa() {
  $('#ledbody').classList.toggle('cup', !!ledCup); $('#ledcup').hidden = !ledCup; if (!ledCup) return;
  const n = CUPS[ledCup].namn; $('#teamp').hidden = true; $('#cupp').hidden = false; $('#cupp').textContent = n + ' · spelarstatistik'; document.title = `${n}, spelarstatistik`;
  $('#srcp').hidden = true; $('#srcc').hidden = ledCup !== 'lundaspelen'; $('#srcf').hidden = ledCup === 'lundaspelen';
  renderLedCup();
}
$('#ledcup').addEventListener('click', (e) => {
  const y = e.target.closest('[data-lcar]'), h = e.target.closest('[data-lck]'), r = e.target.closest('[data-lcp]');
  if (y) { lcS.ar[ledCup] = y.dataset.lcar; renderLedCup(); $('#ledcup [data-lcar][aria-pressed=true]').focus({preventScroll: true}); }
  else if (h) { const k = h.dataset.lck; if (lcS.k === k) lcS.d *= -1; else { lcS.k = k; lcS.d = k === 'namn' ? 1 : -1; } renderLedCup(); $(`#ledcup [data-lck="${k}"] button`).focus({preventScroll: true}); }
  else if (r) { lcS.namn = r.dataset.lcp; renderLedCup(); $('#lcp').scrollIntoView({behavior: 'smooth', block: 'start'}); }
});
""")
open(P, 'w', encoding='utf-8', newline='').write(s); print('klart')
