"""Lägger in live från Lundaspelen i index.html. Idempotent: python3 tools/patch_live.py index.html
Sidan hämtar pågående matcher direkt i besökarens webbläsare. Inget sparas, synken (lundaspelen.py) är oförändrad."""
import sys
F = sys.argv[1]; p = open(F, encoding='utf-8').read()
if 'patch_live' in p: print('redan'); sys.exit(0)
JS = r"""// ---- Live från Lundaspelen (patch_live) ----
// Pågående matcher hämtas direkt i webbläsaren. &nc= måste vara unikt varje gång, annars blockeras svaret.
const LIVE_MS = 20000, liveKalla = {
  nu: () => Date.now(),
  hamta: async (id) => {
    const r = await fetch('https://lundaspelenbasketball.cupmanager.net/rest/results_api/call?call=' + encodeURIComponent(`Match({id:${id}}){away:{team:{}},home:{team:{}},result:{},feed:{events:[{}]}}`) + '&lang=sv&nc=' + Date.now(), {credentials: 'omit', signal: AbortSignal.timeout(12000)});
    if (!r.ok) throw new Error(r.status);
    return (await r.json()).responses;
  }};
const LIVEM = CUP27.flatMap((l) => l.m.map((m) => ({m, l, eg: true}))).concat(CUPX.flatMap((l) => l.m.map((m) => ({m, l, eg: false}))));
const liveStart = (m) => Date.parse(`${m.d}T${m.t}:00+01:00`);
let liveKn = null;
const liveKort = (full) => { // samma kortnamn som resten av sidan
  liveKn = liveKn || new Set(['rod', 'vit', 'region'].flatMap((k) => ALL[k].spelare_match.filter((r) => r.hogsbo).map((r) => r.namn)));
  const w = full.trim().split(/\s+/), t = [...liveKn].filter((n) => n.split(' ')[0].toLowerCase() === w[0].toLowerCase());
  return t.length === 1 ? t[0] : w.length > 1 ? `${w[0]} ${w[w.length - 1][0].toUpperCase()}.` : full;
};
function liveTolka(resp, id, lag) {
  const E = Object.entries(resp).map(([k, v]) => [k, v.entity]), hit = (s) => (E.find(([k]) => k === s) || [])[1];
  const M = hit(`Match({id:${id}})`), R = hit(`MatchResult({id:${id}})`);
  if (!M || !R) throw new Error('svar saknas');
  const namnet = (s) => { const a = hit(`MatchActor({actor:"${s}",id:${id}})`); return (a && a.name && Object.values(a.name)[0]) || ''; };
  const H = namnet('home') === lag ? 'home' : namnet('away') === lag ? 'away' : /^Högsbo/.test(namnet('home')) ? 'home' : 'away';
  const alla = E.filter(([k]) => k.startsWith('MatchEvent(')).map(([, e]) => e).sort((a, b) => a.absoluteTime - b.absoluteTime || a.id - b.id);
  const mal = alla.filter((e) => e.__typename === 'MatchGoal').sort((a, b) => a.homeScore + a.awayScore - b.homeScore - b.awayScore);
  let hs = R.homeGoals || 0, as = R.awayGoals || 0;
  if (!M.finished && mal.length && !(hs + as)) { hs = mal[mal.length - 1].homeScore; as = mal[mal.length - 1].awayScore; }
  // varje poäng måste följa på den förra, annars visas bara ställningen
  let a = 0, b = 0, hel = true;
  mal.forEach((e) => { if (e.side === 'home') a += e.value; else b += e.value; if (a !== e.homeScore || b !== e.awayScore) hel = false; });
  if (a !== hs || b !== as) hel = false;
  const sp = {}, del = [0, 1].map((q) => {
    const iq = (e) => Math.min(e.period, 1) === q, L = mal.filter(iq);
    alla.filter((e) => iq(e) && /Foul|Timeout/.test(e.__typename)).sort((x, y) => x.relativeTime - y.relativeTime).forEach((f) => { const i = L.findIndex((e) => e.relativeTime > f.relativeTime); L.splice(i < 0 ? L.length : i, 0, f); });
    return L.map((e) => {
      const s = e.side === H ? 'h' : 'a', nr = e.playerNr ?? 'x';
      if (s === 'h' && nr !== 'x' && e.playerName) sp[nr] = liveKort(e.playerName);
      return e.__typename === 'MatchGoal' ? s + e.value + nr : /Timeout/.test(e.__typename) ? s + 'Tx' : s + 'F' + nr + ({technical: 't', unsportsmanlike: 'u'}[e.foulType] || '');
    }).join(' ');
  });
  const sst = alla.filter((e) => /^Match(Start|Stop)$/.test(e.__typename)).pop(), q = Math.max(0, ...alla.map((e) => e.period || 0));
  const paus = sst && sst.__typename === 'MatchStop' && sst.period === 0 && sst.relativeTime >= 1100000;
  return {h: H === 'home' ? hs : as, o: H === 'home' ? as : hs, q, slut: !!M.finished, start: !!sst || hs + as > 0, dold: !!R.hideGoalResults, hel, ev: del.join(' | '), sp,
    lage: paus ? 'Paus' : q > 1 ? 'Förlängning' : 'Halvlek ' + (q + 1)};
}
const liveNu = (m) => m.h == null && m.lv;
const livePill = (m) => liveNu(m) ? `<span class="lvp"><i></i>Live · ${m.lv.lage}</span>` : '';
const liveStall = (m) => liveNu(m) ? `<b class="lvs">${m.lv.h}–${m.lv.o}</b>` : '';
let liveSen = 0, liveOk = 0, liveFel = false, livePagar = false, liveSig = '';
const liveSida = () => curView === 'cup' && !/^#lundaspelen-20(25|26)/.test(location.hash) && !document.hidden;
function liveText() {
  const n = LIVEM.filter(({m}) => liveNu(m)).length, el = $('#livest');
  el.hidden = !n && !liveFel;
  el.innerHTML = liveFel ? 'Får ingen kontakt med Lundaspelen just nu. Försöker igen automatiskt.' : `<span class="lvp"><i></i>Live</span> ${n === 1 ? '1 match pågår' : n + ' matcher pågår'}. Senast hämtat ${new Date(liveOk).toLocaleTimeString('sv-SE')}.`;
}
function liveRita() { // rita om utan att tappa läsplats eller markerad knapp
  const sc = [...document.querySelectorAll('#cupt .scroll')].map((x) => x.scrollLeft), y = scrollY, f = document.activeElement;
  const k = f && f.closest('#cupt') ? ['data-sch', 'data-schd', 'data-cupl', 'href'].filter((a) => f.hasAttribute(a)).map((a) => `[${a}="${CSS.escape(f.getAttribute(a))}"]`)[0] : null;
  showCup(location.hash.slice(1).split('-'));
  document.querySelectorAll('#cupt .scroll').forEach((x, i) => { x.scrollLeft = sc[i] || 0; });
  if (k) { const e = $('#cupt ' + k); if (e) e.focus({preventScroll: true}); }
  scrollTo(0, y);
}
async function liveTick() {
  if (livePagar || !liveSida()) return;
  const nu = liveKalla.nu(), L = LIVEM.filter(({m}) => m.h == null && nu > liveStart(m) - 6e5 && (nu < liveStart(m) + 108e5 || !m.sent));
  if (!L.length) return;
  livePagar = true; liveSen = Date.now(); let ok = 0;
  await Promise.all(L.map(async ({m, l, eg}) => {
    try {
      const v = liveTolka(await liveKalla.hamta(m.id), m.id, l.n), gammal = nu > liveStart(m) + 108e5;
      ok++; if (gammal) m.sent = true;
      if (!v.start || v.dold || (gammal && !v.slut)) { m.lv = null; if (eg) m.url = ''; return; }
      m.lv = v;
      if (eg) { if (v.hel) { CUPEV[m.id] = v.ev; Object.assign(l.sp, v.sp); } m.url = v.hel || (!v.slut && CUPEV[m.id]) ? `#lundaspelen-2027-${CUP27.indexOf(l) + 1}-${l.m.indexOf(m) + 1}` : ''; }
      if (v.slut) { m.h = v.h; m.o = v.o; m.prel = true; }
    } catch (e) {}
  }));
  livePagar = false; liveFel = !ok; if (ok) liveOk = Date.now();
  const sig = LIVEM.map(({m}) => m.lv ? [m.h, m.lv.h, m.lv.o, m.lv.lage, m.lv.ev, m.url].join() : '').join('/');
  if (sig !== liveSig && liveSida()) { liveSig = sig; liveRita(); }
  liveText();
}
setInterval(() => { if (Date.now() - liveSen >= LIVE_MS - 500) liveTick(); }, 1000);
document.addEventListener('visibilitychange', () => { if (Date.now() - liveSen > 5000) liveTick(); });
function liveLista(m, l) { // senaste händelserna, nyast först
  let h = 0, o = 0; const U = [];
  CUPEV[m.id].split(' | ').forEach((d, q) => d.split(' ').filter(Boolean).forEach((e) => {
    const eg = e[0] === 'h', k = e[1], nr = e.slice(2).replace(/[tu]$/, ''), vem = nr === 'x' ? (eg ? 'Högsbo' : m.mot) : eg ? l.sp[nr] || 'Nr ' + nr : `${m.mot} nr ${nr}`;
    if (/[123]/.test(k)) { if (eg) h += +k; else o += +k; }
    U.push(`<div class="lvh ${eg ? 'eg' : ''}"><b>${h}–${o}</b><span>${esc(vem)}<small>${k === 'T' ? 'Timeout' : k === 'F' ? 'Foul' : k + ' poäng'} · Halvlek ${q + 1}</small></span></div>`);
  }));
  return U.length ? `<div class="card w"><h2>Senaste händelserna</h2>${U.reverse().slice(0, 8).join('')}</div>` : '';
}
"""
CSS = r"""  .lvp{display:inline-flex;align-items:center;gap:6px;background:#141416;color:#fff;font-size:12px;font-weight:700;line-height:1.3;padding:2px 9px;border-radius:999px;white-space:nowrap}.lvp i{width:8px;height:8px;border-radius:50%;background:#ff4040;animation:lvp 1.6s ease-in-out infinite}@keyframes lvp{50%{opacity:.25}}.cupc .lvp{margin-left:8px}
  .cupm .lvs,.schr .lvs{font-family:var(--hd);font-size:26px;line-height:1;white-space:nowrap}
  #livest{margin:0 0 14px}
  .lvh{display:grid;grid-template-columns:72px minmax(0,1fr);gap:10px;align-items:center;padding:8px 0;border-bottom:1px solid var(--line)}.lvh:last-child{border-bottom:0}.lvh b{font-family:var(--hd);font-size:22px;line-height:1}.lvh small{display:block;color:var(--mut);font-size:13px}.lvh.eg span{font-weight:700}.lvh.eg small{font-weight:400}
"""
R = [
 ("  .cupbk{display:inline-block;", CSS + "  .cupbk{display:inline-block;"),
 ('  <div id="cupt"></div>\n', '  <p class="note" id="livest" hidden></p>\n  <div id="cupt"></div>\n'),
 ("function showCup([, y, nr, mn]) {\n", JS + "function showCup([, y, nr, mn]) {\n"),
 # matchrader
 ("<small>${esc(m.steg)} · ${esc(m.hall)}</small></span><b class=\"${m.h == null", "<small>${esc(m.steg)} · ${esc(m.hall)}</small>${livePill(m)}</span>${liveStall(m) || `<b class=\"${m.h == null"),
 ("`${m.h}–${m.o}`}</b>${m.url ? '<i>›</i></a>' : '</div>'}`;", "`${m.h}–${m.o}`}</b>`}${m.url ? '<i>›</i></a>' : '</div>'}`;"),
 ("<small>${esc(m.hall)} · ${esc(m.steg)}</small></span>${m.h == null ? '' :", "<small>${esc(m.hall)} · ${esc(m.steg)}</small>${livePill(m)}</span>${m.h == null ? liveStall(m) :"),
 ("${x.f === 'eg' && m.h == null ? schSam(m.t) : ''}", "${x.f === 'eg' && m.h == null && !liveNu(m) ? schSam(m.t) : ''}"),
 # matchsidan
 ("$('#cupt').innerHTML = cupMatch(c, l, mt, nr - 1, mn - 1); return; }", "$('#cupt').innerHTML = cupMatch(c, l, liveNu(mt) ? {...mt, h: mt.lv.h, o: mt.lv.o, nu: true} : mt, nr - 1, mn - 1); return; }"),
 ("<p class=\"meta\">${esc(m.steg)}</p></div>\n", "<p class=\"meta\">${esc(m.steg)}${m.nu ? ` ${`<span class=\"lvp\"><i></i>Live · ${m.lv.lage}</span>`}` : ''}</p></div>\n    ${m.nu ? liveLista(m, l) : ''}\n"),
 ("${rad('Slutresultat', m.h, m.o, 1)}", "${rad(m.nu ? 'Ställning' : 'Slutresultat', m.h, m.o, 1)}"),
 ("aria-label=\"Poängförlopp, slutresultat ${m.h}", "aria-label=\"Poängförlopp, ${m.nu ? 'ställning' : 'slutresultat'} ${m.h}"),
 ("const P = CUPEV[m.id].split(' | ').map((x) => x.split(' ')),", "const P = CUPEV[m.id].split(' | ').map((x) => x.split(' ').filter(Boolean)),"),
 ("E.forEach((e, i) => { const x = q + (i + 1) / (E.length + 1);", "E.forEach((e, i) => { const x = q + (i + 1) / Math.max(E.length + 1, m.nu && q === Math.min(m.lv.q, 1) ? 24 : 0);"),
 ("pts.push({...pts[pts.length - 1], x: 2});", "if (!m.nu) pts.push({...pts[pts.length - 1], x: 2});"),
 # lagkort och tabell
 ("${nx ? `<strong>${sp.length ? 'Nästa match'", "${nx ? `${livePill(nx)}<strong>${liveNu(nx) ? `${nx.lv.h}–${nx.lv.o} mot ${esc(nx.mot)}</strong><strong hidden>` : ''}${sp.length ? 'Nästa match'"),
 ("'Tabellen fylls i när matcherna spelats.'}</p>", "'Tabellen fylls i när matcherna spelats.'}${gm.some((m) => m.prel || liveNu(m)) ? ' Den uppdateras en stund efter matchen, inte live.' : ''}</p>"),
 # rutten
 ("if (cup) { showCup(location.hash.slice(1).split('-')); return; }", "if (cup) { showCup(location.hash.slice(1).split('-')); $('#livest').hidden = !liveSida() || !LIVEM.some(({m}) => liveNu(m)); liveTick(); return; }"),
]
for a, b in R:
    assert p.count(a) == 1, (p.count(a), a[:90]); p = p.replace(a, b)
open(F, 'w', encoding='utf-8').write(p); print('ok')
