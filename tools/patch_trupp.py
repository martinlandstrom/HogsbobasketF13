"""Trupp på Lundaspelens lagsidor 2027 (CUP27[].trupp: [nummer, kortnamn]), följer cupens trupp när sidan hämtar tider.
Körs efter patch_tider.py. Idempotent."""
import json, sys
F = sys.argv[1]; p = open(F, encoding='utf-8').read()
if 'patch_trupp' in p: print('redan'); sys.exit(0)
T = [[[1, 'Evelina F.'], [2, 'Atrisa S.'], [5, 'Ida N.'], [10, 'Linnea F.'], [12, 'Maja B.'], [13, 'Lowa V.'], [18, 'Amelie K.'], [71, 'Ingrid E.']],
     [[7, 'Una R.'], [15, 'Malak F.'], [22, 'Tyra G.'], [24, 'Smilla B.'], [30, 'Minou K.'], [36, 'Ingrid T.'], [63, 'Nemi L.'], [64, 'Greta N.'], [92, 'Amina A.']],
     [[4, 'Alma A.'], [8, 'Iris Y.'], [16, 'Lara C.'], [19, 'Billie K.'], [20, 'Alice P.'], [23, 'Vera W.'], [31, 'Sila Z.'], [33, 'Emma S.']]]
a = p.index('const CUP27 = ') + 14; b = p.index(';\n', a); C = json.loads(p[a:b])
for l, t in zip(C, T): l['trupp'] = t
p = p[:a] + json.dumps(C, ensure_ascii=False, separators=(',', ':')) + p[b:]
KORT = r"""// Trupp (patch_trupp): cupens anmälda spelare, förnamn och initial
const cupTrupp = (l) => !l.trupp || !l.trupp.length ? '' : `<div class="card w"><h2>Trupp</h2><p class="note">${l.trupp.length} spelare anmälda till cupen, med tröjnummer.</p><ul class="trupp">${l.trupp.map(([nr, n]) => `<li><b>${esc(nr ?? '')}</b>${esc(n)}</li>`).join('')}</ul></div>`;
"""
R = [
 ("function cupLag(c, l) {\n", KORT + "function cupLag(c, l) {\n"),
 ("    ${l.vag && !sm.length ? `<div class=\"card w\">", "    ${cupTrupp(l)}\n    ${l.vag && !sm.length ? `<div class=\"card w\">"),
 ("  return ny;\n}\nasync function tidTick", "  if (eg && n.trupp && n.trupp.length > 4) {\n    const t = n.trupp.map(([nr, namn]) => [nr, liveKort(namn)]);\n    if (JSON.stringify(t) !== JSON.stringify(l.trupp)) { l.trupp = t; ny = true; }\n  }\n  return ny;\n}\nasync function tidTick"),
 ("l.sp[r.nr + '@' + m.id] || l.sp[r.nr] ||", "l.sp[r.nr + '@' + m.id] || l.sp[r.nr] || truppNamn(l, r.nr) ||"),
 ("vem = nr === 'x' ? (eg ? 'Högsbo' : m.mot) : eg ? l.sp[nr] ||", "vem = nr === 'x' ? (eg ? 'Högsbo' : m.mot) : eg ? l.sp[nr] || truppNamn(l, nr) ||"),
 ("// Trupp (patch_trupp)", "const truppNamn = (l, nr) => ((l.trupp || []).find((t) => String(t[0]) === String(nr)) || [])[1];\n// Trupp (patch_trupp)"),
 ("  .lvp.ny{", "  .trupp{list-style:none;margin:6px 0 0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(140px,1fr));gap:0 18px}.trupp li{display:flex;align-items:center;gap:10px;padding:8px 0;border-bottom:1px solid var(--line)}.trupp b{font-family:var(--hd);font-size:22px;line-height:1;color:var(--red);min-width:28px;text-align:right}\n  .lvp.ny{"),
]
for x, y in R:
    assert p.count(x) == 1, (p.count(x), x[:80]); p = p.replace(x, y)
open(F, 'w', encoding='utf-8').write(p); print('ok')
