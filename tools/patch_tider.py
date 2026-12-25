"""Sidan hämtar tider, hallar, slutspel och tabell från cupen (lib/lundaspelen-tider.js). Körs sist, efter patch_karta.py. Idempotent."""
import sys
F = sys.argv[1]; p = open(F, encoding='utf-8').read()
if 'patch_tider' in p: print('redan'); sys.exit(0)
JS = r"""// ---- Tider från cupen (patch_tider) ----
// Hämtas när Lundaspelen öppnas och därefter var 30:e minut kl. 08 till 20. Svarar inte cupen används GitHub-synkens kopia.
const TIDLAG = Object.entries({88053272: CUP27[0], 88053276: CUP27[1], 89853298: CUP27[2], 88053264: CUPX[0], 88053268: CUPX[1], 88053260: CUPX[2]});
let tidSen = 0, tidPagar = false;
const spelade = (tb) => tb.reduce((n, r) => n + (+r.split('|')[1] || 0) + (+r.split('|')[2] || 0), 0);
function tidIn(l, n) { // lägger in cupens uppgifter för ett lag, true om något ändrats
  const eg = CUP27.includes(l); let ny = false;
  n.m.forEach((r) => {
    let m = l.m.find((x) => x.id === r.id);
    if (!m) { if (!/slutspel/.test(r.steg)) return; m = {...r, h: null, o: null, lag: l.n, url: ''}; l.m.push(m); LIVEM.push({m, l, eg}); ny = true; return; }
    if (m.d !== r.d || m.t !== r.t) { m.t0 = m.t0 || {d: m.d, t: m.t}; m.d = r.d; m.t = r.t; if (m.t0.d === m.d && m.t0.t === m.t) m.t0 = null; ny = true; }
    if (r.hall && m.hall !== r.hall) { m.hall0 = m.hall0 || m.hall; m.hall = r.hall; if (m.hall0 === m.hall) m.hall0 = null; ny = true; }
    if (/slutspel/.test(m.steg) && m.mot !== r.mot) { m.mot = r.mot; ny = true; }
  });
  if (ny) { l.m.sort((a, b) => (a.d + a.t).localeCompare(b.d + b.t)); if (eg) l.m.forEach((m, i) => { if (m.url) m.url = `#lundaspelen-2027-${CUP27.indexOf(l) + 1}-${i + 1}`; }); }
  if (eg && n.tb.length === l.tb.length && spelade(n.tb) > 0 && spelade(n.tb) >= spelade(l.tb) && n.tb.join() !== l.tb.join()) { l.tb = n.tb; ny = true; }
  return ny;
}
async function tidTick() {
  if (tidPagar || !liveSida() || Date.now() > Date.parse('2027-01-07')) return;
  tidPagar = true; tidSen = Date.now(); let ny = false, ok = 0, reserv = null;
  if (!window.CupTider) await new Promise((r) => { const s = document.createElement('script'); s.src = 'lib/lundaspelen-tider.js'; s.onload = s.onerror = r; document.head.append(s); });
  await Promise.all(TIDLAG.map(async ([id, l]) => {
    let n; try { n = await CupTider.hamta(id); ok++; } catch (e) {
      try { reserv = reserv || fetch('https://raw.githubusercontent.com/martinlandstrom/HogsbobasketF13/synk/lundaspelen-2027.json', {cache: 'no-cache'}).then((r) => r.json()); n = (await reserv).lag[id]; } catch (x) {}
    }
    if (n && tidIn(l, n)) ny = true;
  }));
  tidPagar = false;
  if (ok) $('#tidst').textContent = ` Tider hämtade från cupen kl. ${new Date().toLocaleTimeString('sv-SE', {hour: '2-digit', minute: '2-digit'})}.`;
  if (ny && liveSida()) { karSig = ''; liveRita(); }
  if (ny) liveTick();
}
setInterval(() => { const t = new Date().getHours(); if (t >= 8 && t < 20 && Date.now() - tidSen > 18e5) tidTick(); }, 30000);
document.addEventListener('visibilitychange', () => { if (Date.now() - tidSen > 6e4) tidTick(); });
const tidPill = (m) => m.h != null ? '' : (m.t0 ? `<span class="lvp ny">Ny tid <s>${m.t0.d !== m.d ? esc(kortDag(m.t0)) + ' ' : ''}${esc(m.t0.t)}</s></span>` : '') + (m.hall0 ? `<span class="lvp ny">Ny hall <s>${esc(m.hall0)}</s></span>` : '') + (m.koll && !m.lv && liveKalla.nu() > liveStart(m) + 3e5 && liveKalla.nu() < liveStart(m) + 108e5 ? '<span class="lvp vt">Inte startad än enligt cupen</span>' : '');
"""
R = [
 ("function showCup([, y, nr, mn]) {\n", JS + "function showCup([, y, nr, mn]) {\n"),
 ("<i></i>Live · ${m.lv.lage}</span>` : '';\nconst liveStall", "<i></i>Live · ${m.lv.lage}</span>` : tidPill(m);\nconst liveStall"),
 ("      if (!v.start || v.dold", "      m.koll = !v.start; if (!v.start || v.dold"),
 ("const sig = LIVEM.map(({m}) => m.lv ? ", "const sig = LIVEM.map(({m}) => m.h == null && m.koll && liveKalla.nu() > liveStart(m) + 3e5 ? 'v' : m.lv ? "),
 ("' Den uppdateras en stund efter matchen, inte live.'", "' Den följer cupens tabell och är inte live.'"),
 ("Uppdaterad 24 dec 2026.</p>\n", "Uppdaterad 24 dec 2026.<span id=\"tidst\"></span></p>\n"),
 ("LIVEM.some(({m}) => liveNu(m)); liveTick(); return; }", "LIVEM.some(({m}) => liveNu(m)); liveTick(); if (Date.now() - tidSen > 6e4) tidTick(); return; }"),
 ("  #livest{margin", "  .lvp.ny{background:#ffd23f;color:#141416;margin:3px 6px 0 0}.lvp.vt{background:var(--line);color:var(--ink);margin-top:3px}.lvp{white-space:normal}\n  #livest{margin"),
 (': ms.length ? \'\' : \'<p class="note">Inga matcher.</p>\';', ': ms.length ? \'\' : `<p class="note">${sp && vis.some((x) => !x.l.slut) ? \'Matcher läggs in om laget går vidare.\' : \'Inga matcher.\'}</p>`;'),
]
for a, b in R:
    assert p.count(a) == 1, (p.count(a), a[:90]); p = p.replace(a, b)
open(F, 'w', encoding='utf-8').write(p); print('ok')
