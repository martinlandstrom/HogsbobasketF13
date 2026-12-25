"""Webbapp: länk till manifestet och en ruta som leder till installera/. Idempotent.
Kör sist om index.html byggs om: python3 tools/patch_app.py index.html"""
import sys
F = sys.argv[1]; p = open(F, encoding='utf-8').read()
if 'patch_app' in p: print('redan'); sys.exit(0)
RUTA = """<!-- patch_app -->
<style>#appr{display:flex;align-items:center;gap:12px;background:var(--card);border-bottom:1px solid var(--line);padding:8px 8px 8px 16px}#appr[hidden]{display:none}#appr img{width:40px;height:40px;border-radius:9px;flex:none}#appr span{flex:1;line-height:1.25}#appr a{flex:none;background:var(--red);color:#fff;text-decoration:none;font:700 18px/44px var(--hd);padding:0 16px;border-radius:999px}#appr button{flex:none;border:0;background:none;width:44px;height:44px;font-size:24px;line-height:1;color:var(--mut);cursor:pointer}</style>
<div id="appr" hidden><img src="icon-192.png" alt=""><span>Ha sidan som app på telefonen</span><a href="installera/">Visa hur</a><button type="button" aria-label="Stäng">×</button></div>
<script>
(() => {
  // Visas bara på telefon och platta, inte i appen och inte efter att man stängt den
  const r = document.getElementById('appr'); let bort = false;
  try { bort = localStorage.getItem('app-ruta') === 'bort'; } catch (e) {}
  const app = matchMedia('(display-mode: standalone)').matches || navigator.standalone;
  r.hidden = bort || app || !matchMedia('(pointer: coarse)').matches;
  r.querySelector('button').addEventListener('click', () => { r.hidden = true; try { localStorage.setItem('app-ruta', 'bort'); } catch (e) {} });
  addEventListener('appinstalled', () => { r.hidden = true; });
})();
</script>
"""
R = [
 ('<link rel="apple-touch-icon" href="apple-touch-icon.png">', '<link rel="manifest" href="manifest.webmanifest">\n<link rel="apple-touch-icon" href="apple-touch-icon.png">'),
 ('<main class="wrap">', RUTA + '<main class="wrap">'),
]
for a, b in R:
    assert p.count(a) == 1, (p.count(a), a); p = p.replace(a, b)
open(F, 'w', encoding='utf-8').write(p); print('ok')
