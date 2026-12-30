"""Sidan Nästa match (#nasta) och en ruta överst på Säsong som leder dit.
Våra siffror räknas ur ALL.region, motståndarens ligger i NASTA (Profixio, 30 dec 2026). Körs sist. Idempotent.
Ny match: byt innehållet i NASTA direkt i index.html. Rutan försvinner av sig själv efter NASTA.till."""
import sys
F = sys.argv[1]; p = open(F, encoding='utf-8').read()
if 'patch_nasta' in p: print('redan'); sys.exit(0)
JS = r"""// ---- Nästa match (patch_nasta): våra siffror ur ALL, motståndarens ur NASTA ----
const NASTA = {lag: 'region', serie: 'Regionsserie DU14', mot: 'Västervik', dag: 'Lördag 6 februari', tid: '12:30', hall: 'Sörgårdshallen', till: '2027-02-06T14:30+01:00', per: '30 dec 2026',
  v: 3, f: 2, plats: 5, gj: 201, ins: 187, form: 'F V V',
  q: [[64, 52], [33, 56], [45, 40], [59, 39]],
  sp: [['22', 'nr 12 i oktober', [16, 2, 13, 10, 11]], ['9', '', [4, 6, 14, 8, 10]], ['13', '', [3, 4, 9, 12, 5]], ['7', '', [10, 1, 0, 2, 18]]],
  res: [['10 okt', 'Växjö Ravens', 51, 11], ['10 okt', 'Marbo', 24, 66], ['10 okt', 'Kvarnby', 38, 45], ['21 nov', 'Kungsbacka', 44, 23], ['21 nov', 'Ytterby', 44, 42]],
  punkter: [['Andra kvarten är vår', 'Vi har vunnit den i alla fem matcherna, med 6,4 poäng i snitt. Går vi ut med samma energi igen kan vi skaffa oss ett försprång före paus.'],
    ['Sista kvarten är vår chans att växa', 'Här kan vi ta nästa steg. Västervik brukar avsluta starkt, så orkar vi hålla ihop spelet och kämpa om varje boll hela vägen har vi goda chanser även i en jämn match.'],
    ['Försvaret bär oss', 'Vi släpper bara in 31 poäng per match. När vi försvarar tillsammans blir det svårt för vilket lag som helst.'],
    ['Vår insats avgör', 'Lagen har lika många vinster i höst. Spelar vi vårt spel och vinner går vi om Västervik i tabellen.']],
  form2: 'Nr 22 har gjort minst 10 poäng i tre matcher i rad och nr 7 gjorde 18 senast. Hittar vi dem tidigt i försvaret och hjälper varandra tar vi bort mycket av deras spel. Nästan alla deras poäng kommer på tvåpoängare och straffar, så bra positioner och få onödiga fouls lönar sig för oss.',
  sen: [['6 feb', '16:00', 'Kungsbacka', 'Sörgårdshallen'], ['13 mar', '10:00', 'Marbo', 'Kinnahallen'], ['13 mar', '18:45', 'Ytterby', 'Kinnahallen']]};
const nastaPa = () => Date.now() < Date.parse(NASTA.till);
function nastaRuta() {
  const el = $('#nastar'), vis = nastaPa() && curView === 'sasong' && S === SEASONS[0]; el.hidden = !vis;
  if (vis) el.innerHTML = `<a href="#nasta"><span><small>Nästa seriematch, Region</small>Vi mot ${esc(NASTA.mot)}<small>${esc(NASTA.dag)}, ${esc(NASTA.hall)}</small></span><b>${esc(NASTA.tid)}</b><i>›</i></a>`;
}
function nastaVisa() {
  const N = NASTA, X = ALL[N.lag], ms = [...X.matcher].sort((a, b) => (a.datum + a.tid).localeCompare(b.datum + b.tid)), n = ms.length, k = N.v + N.f;
  const su = (f) => ms.reduce((a, m) => a + m[f], 0), r1 = (v) => (Math.round(v * 10) / 10).toFixed(1).replace('.', ','), v = ms.filter((m) => m.hogsbo > m.mot).length;
  const me = X.tabell.find((r) => r.lag === X.team), d1 = (x) => (x < 0 ? '−' : '+') + r1(Math.abs(x)), kl = (x) => x < 0 ? 'neg' : 'pos';
  const rad = [['Vinster och förluster', `${v} och ${n - v}`, `${N.v} och ${N.f}`], ['Tabellplats', me ? me.plats : '', N.plats], ['Poäng per match', r1(su('hogsbo') / n), r1(N.gj / k)], ['Insläppta per match', r1(su('mot') / n), r1(N.ins / k)],
    ['Senaste tre', ms.slice(-3).map((m) => m.hogsbo > m.mot ? 'V' : 'F').join(' '), N.form]];
  const tot = N.sp.map((s) => s[2].reduce((a, b) => a + b, 0)), and = Math.round(100 * tot.reduce((a, b) => a + b, 0) / N.gj);
  document.title = `Nästa match, vi mot ${N.mot}`;
  $('#nm').innerHTML = `<p class="lead">Vi mot <b>${esc(N.mot)}</b></p><p class="sub">${esc(N.dag)} kl. ${esc(N.tid)}, ${esc(N.hall)}. ${esc(N.serie)}.${nastaPa() ? '' : ' Matchen är spelad.'}</p>
  <div class="grid"><div class="card"><h2>Hösten i Region</h2><table><thead><tr><th class="l"></th><th>Vi</th><th>${esc(N.mot)}</th></tr></thead><tbody>${rad.map((r) => `<tr><td class="l">${r[0]}</td><td>${r[1]}</td><td>${r[2]}</td></tr>`).join('')}</tbody></table></div>
  <div class="card"><h2>Kvart för kvart</h2><p class="note">Poängskillnad per match i snitt.</p><table><thead><tr><th class="l">Kvart</th><th>Vi</th><th>${esc(N.mot)}</th></tr></thead><tbody>${N.q.map((q, i) => { const a = (su('h_q' + (i + 1)) - su('m_q' + (i + 1))) / n, b = (q[0] - q[1]) / k; return `<tr><td class="l">Q${i + 1}</td><td class="${kl(a)}">${d1(a)}</td><td class="${kl(b)}">${d1(b)}</td></tr>`; }).join('')}</tbody></table></div>
  <div class="card w"><h2 style="margin-bottom:8px">Vårt fokus</h2>${N.punkter.map(([a, b]) => `<p class="nmp"><b>${esc(a)}</b>${esc(b)}</p>`).join('')}</div>
  <div class="card w"><h2>Deras poänggörare</h2><p class="note">De här fyra står för ${and} % av lagets poäng. Senaste matchen står sist.${N.sp.filter((s) => s[1]).map((s) => ` Nr ${s[0]} hade ${esc(s[1])}.`).join('')}</p><div class="scroll"><table><thead><tr><th class="l">Nr</th><th class="l">Match för match</th><th>Poäng</th><th>Snitt</th></tr></thead><tbody>${N.sp.map((s, i) => `<tr><td class="l"><b>${s[0]}</b></td><td class="l">${s[2].join(', ')}</td><td>${tot[i]}</td><td>${r1(tot[i] / s[2].length)}</td></tr>`).join('')}</tbody></table></div><p class="nmp" style="margin-top:12px"><b>Så möter vi dem</b>${esc(N.form2)}</p></div>
  <div class="card"><h2>${esc(N.mot)}s matcher</h2><p class="note">${esc(N.mot)} först.</p>${N.res.map((r) => `<div class="cupm"><span class="t">${r[0]}</span><span>${esc(r[1])}</span><b class="${kl(r[2] - r[3])}">${r[2]}–${r[3]}</b></div>`).join('')}</div>
  <div class="card"><h2>Sedan i Region</h2>${N.sen.map((r) => `<div class="cupm"><span class="t">${r[0]}</span><span>${esc(r[2])}<small>${esc(r[3])}</small></span><b>${r[1]}</b></div>`).join('')}<p class="note" style="margin-top:12px">Vårens matcher i DU14A och DU14B var inte inlagda i Profixio ${esc(N.per)}.</p></div></div>
  <p class="note" style="margin-top:16px">Fem matcher per lag är ett litet underlag. Källa: Profixio, hämtat ${esc(N.per)}.</p>`;
}
"""
HTML = """<section id="v-nasta" hidden><style>#nm{max-width:960px}#nm td small{display:block;color:var(--mut);font-weight:400;white-space:nowrap}.nmp{margin:0 0 12px}.nmp b{display:block}
  #nastar{background:var(--card);border-radius:12px;border-left:6px solid var(--red);box-shadow:0 1px 6px #0002;padding:6px 14px;margin:0 0 18px}#nastar a{display:flex;align-items:center;gap:10px;min-height:56px;color:inherit;text-decoration:none;font-weight:700}#nastar span{flex:1;min-width:0}#nastar small{display:block;font-weight:400;font-size:13px;color:var(--mut)}#nastar b{font-family:var(--hd);font-size:26px;line-height:1}#nastar i{font-style:normal;color:var(--red);font-size:22px}</style><div id="nm"></div></section>
"""
R = [
 ('<div id="puff" hidden></div>\n', '<div id="puff" hidden></div>\n<div id="nastar" hidden></div>\n'),
 ('<section id="v-klubb" hidden>', HTML + '<section id="v-klubb" hidden>'),
 ("$('#t-' + k).setAttribute('aria-selected', k === v); });", "$('#t-' + k).setAttribute('aria-selected', k === v); });\n  $('#v-nasta').hidden = v !== 'nasta';"),
 ("  curView = 'cup'; $('#puff').hidden = true;", "  curView = 'cup'; $('#puff').hidden = $('#nastar').hidden = $('#v-nasta').hidden = true;"),
 ("|| t0 === 'klubb') && M ? T", "|| t0 === 'klubb') && M ? T"),
 ("  else curView = t0 === 'klubb' ? 'klubb' :", "  else curView = t0 === 'nasta' ? 'nasta' : t0 === 'klubb' ? 'klubb' :"),
 ("klVisa(location.hash.slice(7));\n  puffRita();", "klVisa(location.hash.slice(7)); if (curView === 'nasta') nastaVisa(); nastaRuta();\n  puffRita();"),
 ("!['cup', 'spelare', 'klubb'].includes(curView)))", "!['cup', 'spelare', 'klubb', 'nasta'].includes(curView)))"),
 ("(['cup', 'spelare', 'klubb'].includes(curView) ? 'sasong'", "(['cup', 'spelare', 'klubb', 'nasta'].includes(curView) ? 'sasong'"),
 ("function route() {\n", JS + "function route() {\n"),
]
for a, b in R:
    assert p.count(a) == 1, (p.count(a), a[:90]); p = p.replace(a, b)
open(F, 'w', encoding='utf-8').write(p); print('ok')
