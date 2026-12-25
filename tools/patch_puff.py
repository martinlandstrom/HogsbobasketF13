"""Ruta på statistiksidorna 1 till 5 januari 2027: pågående matcher live, annars nästa match i Lundaspelen. Bara våra tre lag.
Körs efter patch_trupp.py. Idempotent."""
import sys
F = sys.argv[1]; p = open(F, encoding='utf-8').read()
if 'patch_puff' in p: print('redan'); sys.exit(0)
JS = r"""// ---- Ruta på startsidan under cupen (patch_puff) ----
const puffTid = () => liveKalla.nu() >= Date.parse('2027-01-01T00:00+01:00') && liveKalla.nu() < Date.parse('2027-01-06T00:00+01:00');
const puffSida = () => !['cup', 'spelare'].includes(curView) && puffTid();
let puffHtml = '';
function puffRita() {
  const el = $('#puff'), vis = puffSida(); el.hidden = !vis; if (!vis) return;
  const lag = SCHL.filter((x) => x.f === 'eg'), nu = lag.flatMap((x) => x.l.m.filter(liveNu).map((m) => [x, m]));
  const N = lag.map((x) => [x, nasta(x)]).filter(([, m]) => m && !liveNu(m)).sort((a, b) => (a[1].d + a[1].t).localeCompare(b[1].d + b[1].t))[0];
  const idag = new Date(liveKalla.nu()).toLocaleDateString('sv-SE', {timeZone: 'Europe/Stockholm'});
  const h = '<span class="pt">Lundaspelen</span>' + (nu.length ? nu.map(([x, m]) => `<a href="${m.url || '#lundaspelen-schema'}"><span>${esc(x.namn)} mot ${esc(m.mot)}<br>${livePill(m)}</span><b>${m.lv.h}–${m.lv.o}</b><i>›</i></a>`).join('')
    : N ? `<a href="#lundaspelen-schema"><span><small>Nästa match</small>${esc(N[0].namn)} mot ${esc(N[1].mot)}<small>${esc(N[1].hall)}</small>${tidPill(N[1])}</span><b>${N[1].d === idag ? '' : `<small>${esc(kortDag(N[1]))}</small>`}${esc(N[1].t)}</b><i>›</i></a>`
    : '<a href="#lundaspelen-schema"><span>Schema, resultat och slutspel</span><i>›</i></a>');
  if (h !== puffHtml) { puffHtml = h; el.innerHTML = h; }
}
setInterval(puffRita, 30000);
"""
R = [
 ("const liveSida = () => curView === 'cup' && !/^#lundaspelen-20(25|26)/.test(location.hash) && !document.hidden;",
  "const liveSida = () => !document.hidden && (curView === 'cup' ? !/^#lundaspelen-20(25|26)/.test(location.hash) : puffSida());"),
 ("function liveRita() { // rita om utan att tappa läsplats eller markerad knapp\n", "function liveRita() { // rita om utan att tappa läsplats eller markerad knapp\n  if (curView !== 'cup') { puffRita(); return; }\n"),
 ("function showCup([, y, nr, mn]) {\n", JS + "function showCup([, y, nr, mn]) {\n"),
 ("  curView = 'cup'; if (!kar) karBort();", "  curView = 'cup'; $('#puff').hidden = true; if (!kar) karBort();"),
 ("<main class=\"wrap\">\n", "<main class=\"wrap\">\n<div id=\"puff\" hidden></div>\n"),
 ("  .lvp.ny{", "  #puff{background:var(--card);border-radius:12px;border-left:6px solid var(--red);box-shadow:0 1px 6px #0002;padding:12px 14px 4px;margin:0 0 18px}#puff .pt{font-family:var(--hd);font-weight:700;font-size:19px;line-height:1;text-transform:uppercase;color:var(--red)}#puff a{display:flex;align-items:center;flex-wrap:nowrap;gap:10px;min-height:48px;padding:6px 0;color:inherit;text-decoration:none;font-weight:700}#puff a+a{border-top:1px solid var(--line)}#puff a>span:not(.lvp){flex:1;min-width:0}#puff small{display:block;font-weight:400;font-size:13px;color:var(--mut)}#puff b{font-family:var(--hd);font-size:26px;line-height:1;white-space:nowrap;text-align:right}#puff .lvp{flex:none}#puff i{font-style:normal}#puff a>i{color:var(--red);font-size:22px}\n  .lvp.ny{"),
]
for a, b in R:
    assert p.count(a) == 1, (p.count(a), a[:90]); p = p.replace(a, b)
i = p.index("  karBort(); cupChrome(false); if (!ledAll)"); a = "  view(curView);\n}"; j = p.index(a, i)
p = p[:j] + "  view(curView);\n  puffRita(); if (puffSida()) { liveTick(); if (Date.now() - tidSen > 6e4) tidTick(); }\n}" + p[j + len(a):]
open(F, 'w', encoding='utf-8').write(p); print('ok')
