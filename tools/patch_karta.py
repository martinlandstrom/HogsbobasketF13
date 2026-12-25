"""Lägger in Lundaspelens karta (#lundaspelen-karta) i index.html. Kör efter patch_live.py. Idempotent.
Kartan ritas med Leaflet och MapLibre (lib/), egen stil på OpenFreeMaps vektordata. OpenStreetMaps kartbilder är reserv."""
import sys
F = sys.argv[1]; p = open(F, encoding='utf-8').read()
if 'patch_karta' in p: print('redan'); sys.exit(0)
JS = r"""// ---- Karta (patch_karta) ----
// Lägen ur cupens hallregister, Fäladshallen ur OpenStreetMap: [namn, lat, lng, adress]. Hedda ligger i samma kvarter som Bollhuset.
const HALLAR = [['Bollhuset', 55.703949, 13.17765, 'Fasanvägen 2, Lund'], ['Eoshallen', 55.696596, 13.201245, 'Arkivgatan 32, Lund'], ['Fäladshallen', 55.723914, 13.200092, 'Svenshögsvägen 25, Lund'], ['Gunnesbohallen', 55.72509, 13.166589, 'Gunnesbovägen 2, Lund'], ['Hedda Idrottshall', 55.703873, 13.177652, 'Vid Bollhuset, Lund'], ['Idrottshallen', 55.700979, 13.184199, 'Högevallsgatan, Lund'], ['ISLK', 55.701741, 13.204683, 'Linnégatan 2, Lund'], ['Katedralskolan', 55.700371, 13.189839, 'Stora Södergatan 22, Lund'], ['Lerbäckshallen', 55.713612, 13.181652, 'Öresundsvägen 2, Lund'], ['Slättängshallen', 55.678718, 13.073455, 'Industrigatan 1, Lomma'], ['Sparbanken Skåne Arena', 55.697252, 13.179815, 'Stattenavägen 25, Lund'], ['St Lars sportcenter', 55.688275, 13.183632, 'S:t Lars väg 92, Lund'], ['Tunahallen', 55.706958, 13.214722, 'Warholms väg 10, Lund'], ['Victoriastadion', 55.717935, 13.200959, 'Lovisastigen 4, Lund'], ['Vikingahallen', 55.698177, 13.243981, 'Tre högars väg 7, Lund'], ['Vipeholmshallen', 55.702289, 13.223981, 'Vipeholmsvägen 80 H, Lund'], ['Östra Torn', 55.710543, 13.23962, 'Musikantvägen 3, Lund']].map(([n, la, ln, adr]) => ({n, la, ln, adr}));
const hallen = (s) => HALLAR.find((h) => h.n === s.replace(/ [A-D]$/, ''));
// Boendet är krypterat och visas bara för den som öppnat familjelänken (#lundaspelen-karta-NYCKEL). Nyckeln finns inte i repot.
const BOENDE = {iv: 'U+OSZWWc5ktfOrNv', ct: 'c7z5dl6hecJ+6DWqulKSmx6NhPMK0cji+CHFeWHm1XbN3Z6gWTAl42yprQ+bCDEatL1LHP6losgy4j5EDoRJrZ4UCI2Vydgy8UdJDxsttUYAV+ozDc7zEThxTOlu34+uHY1eSfX8DJjDvKPqsdHRTJftNl29uV1QyYmemLl75Hlu7V98ZMm9ofEc+oUDZOlTcwulXuW8urijCvgmX9kVF2Ws34cw/J/9JPehLn1VizM='};
let karBo = null;
async function karLasUpp(nyckel) {
  try {
    const u = (s) => Uint8Array.from(atob(s), (c) => c.charCodeAt(0)), k = await crypto.subtle.importKey('raw', await crypto.subtle.digest('SHA-256', new TextEncoder().encode(nyckel)), 'AES-GCM', false, ['decrypt']);
    karBo = JSON.parse(new TextDecoder().decode(await crypto.subtle.decrypt({name: 'AES-GCM', iv: u(BOENDE.iv)}, k, u(BOENDE.ct)))); karBo.bo = true;
    try { localStorage.setItem('lundaspelen-boende', nyckel); } catch (e) {}
    if (karta) { karSig = ''; karNalar(); karPassa(); } karInfo(); karRuta();
  } catch (e) {}
}
const HUS = '<svg viewBox="0 0 60 64" aria-hidden="true"><clipPath id="khusk"><path d="M30 5 55 27H50V58H10V27H5Z"/></clipPath><path d="M30 5 55 27H50V58H10V27H5Z" fill="#d42222" stroke="#fff" stroke-width="7" stroke-linejoin="round"/><g clip-path="url(#khusk)"><path d="M0 0H60V64H0Z" fill="#bc1a1c"/><image href="apple-touch-icon.png" x="9" y="16" width="42" height="42"/></g></svg>';
// nästa match: pågående eller första ospelade. Ospelade som borde vara slut hoppas över.
const nasta = (x) => x.l.m.filter((m) => m.h == null && (liveNu(m) || liveStart(m) > liveKalla.nu() - 54e5)).sort((a, b) => (a.d + a.t).localeCompare(b.d + b.t))[0];
const vagUrl = (h) => /iPhone|iPad|Macintosh/.test(navigator.userAgent) ? `https://maps.apple.com/?daddr=${h.la},${h.ln}&q=${encodeURIComponent(h.n)}` : `https://www.google.com/maps/dir/?api=1&destination=${h.la},${h.ln}`;
const vagLank = (h) => `<a class="kvag" href="${vagUrl(h)}" target="_blank" rel="noopener">Vägbeskrivning</a>`;
const meter = (a, b) => { const r = Math.PI / 180, x = Math.sin((a.la - b.la) * r / 2) ** 2 + Math.cos(a.la * r) * Math.cos(b.la * r) * Math.sin((a.ln - b.ln) * r / 2) ** 2; return 12742000 * Math.asin(Math.sqrt(x)); };
const kmText = (m) => m < 950 ? Math.max(10, Math.round(m / 10) * 10) + ' m' : f1(Math.round(m / 100) / 10) + ' km';
const avst = (h) => [karPos && kmText(meter(h, karPos)) + ' från dig', karBo && !h.bo && kmText(meter(h, karBo)) + ' från boendet'].filter(Boolean).join(', ') + ' (fågelvägen)';
const harAvst = (h) => karPos || (karBo && !h.bo);
let karta = null, karLager = null, karJag = null, karPos = null, karVakt = null, karSig = '', karText = '';
const kortDag = (m) => (SCHD.find(([d]) => d === m.d) || ['', m.d])[1];
// Avskalad karta i Högsbos färger: egen stil på öppna vektordata från OpenFreeMap (OpenStreetMap)
const karMork = () => { const t = document.documentElement.dataset.theme; return t ? t === 'dark' : matchMedia('(prefers-color-scheme:dark)').matches; };
function karStil(mork) {
  const F = mork ? {bg: '#1a1a1e', gron: '#202226', vat: '#26303a', hus: '#232328', liten: '#2e2e35', stor: '#5a2a2d', led: '#8a2529', jarn: '#45454e', text: '#a3a3ad', halo: '#1a1a1e', namn: '#f1f1f3'}
    : {bg: '#f1f1f3', gron: '#e8e9e9', vat: '#d5dbe2', hus: '#e8e8eb', liten: '#ffffff', stor: '#f0c4c4', led: '#d97f7f', jarn: '#c3c3ca', text: '#62626a', halo: '#f7f7f8', namn: '#820000'};
  const b = (...z) => ['interpolate', ['exponential', 1.4], ['zoom'], ...z], ar = (...k) => ['match', ['get', 'class'], k, true, false], namn = ['coalesce', ['get', 'name:sv'], ['get', 'name']];
  const lag = (id, type, sl, x) => ({id, type, source: 'k', 'source-layer': sl, ...x}), yta = (id, sl, farg, x) => lag(id, 'fill', sl, {paint: {'fill-color': farg}, ...x});
  const vag = (id, k, farg, w, minzoom) => lag(id, 'line', 'transportation', {minzoom, filter: ar(...k), layout: {'line-cap': 'round', 'line-join': 'round'}, paint: {'line-color': farg, 'line-width': w}});
  const txt = (id, sl, k, layout, farg, x) => lag(id, 'symbol', sl, {filter: ar(...k), layout: {'text-field': namn, 'text-font': ['Noto Sans Regular'], ...layout}, paint: {'text-color': farg, 'text-halo-color': F.halo, 'text-halo-width': 1.5}, ...x});
  return {version: 8, glyphs: 'https://tiles.openfreemap.org/fonts/{fontstack}/{range}.pbf', sources: {k: {type: 'vector', url: 'https://tiles.openfreemap.org/planet'}}, layers: [
    {id: 'bg', type: 'background', paint: {'background-color': F.bg}},
    yta('gron', 'landcover', F.gron, {filter: ar('wood', 'grass')}), yta('park', 'park', F.gron), yta('vatten', 'water', F.vat),
    lag('a', 'line', 'waterway', {paint: {'line-color': F.vat, 'line-width': b(11, 1, 16, 4)}}), yta('hus', 'building', F.hus, {minzoom: 14}),
    lag('jarnvag', 'line', 'transportation', {filter: ar('rail'), paint: {'line-color': F.jarn, 'line-width': b(11, 1, 16, 2.5)}}),
    vag('gang', ['path'], F.liten, b(14, .6, 17, 2), 14.5), vag('liten', ['minor', 'service'], F.liten, b(12, .8, 14, 2, 17, 10), 12), vag('mellan', ['tertiary'], F.liten, b(11, 1, 14, 3.5, 17, 14), 11),
    vag('stor', ['secondary', 'primary'], F.stor, b(10, 1, 14, 4, 17, 15), 9), vag('led', ['trunk', 'motorway'], F.led, b(9, 1.2, 14, 5, 17, 16), 6),
    txt('gata', 'transportation_name', ['primary', 'secondary', 'tertiary', 'minor'], {'symbol-placement': 'line', 'symbol-spacing': 350, 'text-size': b(14, 10.5, 17, 13)}, F.text, {minzoom: 14}),
    txt('omrade', 'place', ['suburb', 'quarter', 'neighbourhood', 'village', 'hamlet'], {'text-size': 11.5, 'text-max-width': 7, 'text-padding': 8}, F.text, {minzoom: 11, maxzoom: 16}),
    txt('ort', 'place', ['city', 'town'], {'text-font': ['Noto Sans Bold'], 'text-size': b(8, 12, 13, 17)}, F.namn, {maxzoom: 13.5})]};
}
let karGl = null;
const karOsm = '© <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OpenStreetMap</a>';
function karReserv() { // vanliga kartbilder om vektorkartan inte går att visa
  if (!karta) return; if (karGl) { try { karGl.remove(); } catch (e) {} karGl = null; }
  L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {maxZoom: 19, attribution: karOsm}).addTo(karta);
}
function karBotten() {
  const min = karta;
  if (!window.maplibregl || !L.maplibreGL) { karReserv(); return; }
  try {
    karGl = L.maplibreGL({style: karStil(karMork()), attribution: `<a href="https://openfreemap.org" target="_blank" rel="noopener">OpenFreeMap</a> © <a href="https://www.openmaptiles.org/" target="_blank" rel="noopener">OpenMapTiles</a> ${karOsm}`}).addTo(karta);
    const g = karGl.getMaplibreMap(); let klar = false;
    g.once('load', () => { klar = true; });
    setTimeout(() => { if (!klar && karta === min && karGl) karReserv(); }, 10000);
  } catch (e) { karReserv(); }
}
matchMedia('(prefers-color-scheme:dark)').addEventListener('change', () => { if (karGl) karGl.getMaplibreMap().setStyle(karStil(karMork())); });
let karFiler = null;
function karLadda() { // Leaflet krävs, MapLibre är bara bakgrunden
  const css = (f) => { const c = document.createElement('link'); c.rel = 'stylesheet'; c.href = 'lib/' + f; document.head.append(c); };
  const js = (f) => new Promise((ok, fel) => { const s = document.createElement('script'); s.src = 'lib/' + f; s.onload = ok; s.onerror = () => { s.remove(); fel(new Error(f)); }; document.head.append(s); });
  if (!karFiler) {
    css('leaflet.css'); css('maplibre-gl.css');
    karFiler = Promise.all([js('leaflet.js'), js('maplibre-gl.js').catch(() => {})]).then(() => window.maplibregl && js('leaflet-maplibre-gl.js').catch(() => {}));
    karFiler.catch(() => { karFiler = null; });
  }
  return karFiler;
}
function karBort() { if (karVakt != null) navigator.geolocation.clearWatch(karVakt); karVakt = null; karJag = null; karPos = null; karText = ''; karHall = null; if (karta) karta.remove(); karta = karGl = null; }
function karFoljMig() {
  if (!navigator.geolocation) { karText = 'Telefonen kan inte ge någon position.'; karInfo(); return; }
  if (karVakt != null) { if (karPos && karta) karta.setView([karPos.la, karPos.ln], 15); return; }
  karText = 'Letar efter din position.'; karInfo(); let forsta = true;
  karVakt = navigator.geolocation.watchPosition((g) => {
    if (!karta) return;
    karPos = {la: g.coords.latitude, ln: g.coords.longitude}; karText = '';
    const ll = [karPos.la, karPos.ln];
    if (!karJag) karJag = L.layerGroup([L.circle(ll, {radius: g.coords.accuracy, color: '#1d7bff', weight: 1, fillOpacity: .12, interactive: false}), L.marker(ll, {icon: L.divIcon({className: 'kjag', iconSize: [20, 20]}), zIndexOffset: 2000, title: 'Du är här', alt: 'Du är här'})]).addTo(karta);
    else karJag.eachLayer((x) => { x.setLatLng(ll); if (x.setRadius) x.setRadius(g.coords.accuracy); });
    if (forsta) { forsta = false; if (!karHall) karPassa(); }
    karInfo(); karRuta();
  }, (e) => {
    if (karPos && e.code !== 1) return; // tappad signal, behåll senaste läget
    navigator.geolocation.clearWatch(karVakt); karVakt = null;
    karText = e.code === 1 ? 'Platsen är avstängd för sidan. Tillåt plats för webbläsaren i telefonens inställningar och försök igen.' : 'Hittar ingen position just nu. Försök igen om en stund.'; karInfo();
  }, {enableHighAccuracy: true, maximumAge: 10000, timeout: 20000});
}
function karPassa() { // visa nästa hallar, och dig om du är i närheten
  if (!karta) return;
  const H = schLag().map(nasta).filter(Boolean).map((m) => hallen(m.hall)).filter(Boolean), P = (H.length ? H : HALLAR.filter((h) => h.n !== 'Slättängshallen')).map((h) => [h.la, h.ln]);
  if (karBo) P.push([karBo.la, karBo.ln]);
  if (karPos && Math.hypot(karPos.la - 55.705, (karPos.ln - 13.195) * .56) < .25) P.push([karPos.la, karPos.ln]);
  karta.fitBounds(P, {paddingTopLeft: [50, 60], paddingBottomRight: [165, 50], maxZoom: 15});
}
function karInfo() {
  const el = $('#karinfo'); if (!el) return;
  $('#karjag').textContent = karVakt != null && karPos ? 'Centrera på mig' : 'Visa var jag är';
  const t = $('#kartext'); t.textContent = karText; t.hidden = !karText;
  el.innerHTML = schLag().map((x) => {
    const m = nasta(x), h = m && hallen(m.hall);
    if (!m) return `<div class="schr f-${x.f}"><span class="t"></span><span class="mi"><span class="sl">${esc(x.namn)}</span><strong>${x.l.slut ? 'Färdigspelat' : 'Nästa match är inte klar än'}</strong>${x.l.slut ? `<small>${esc(x.l.slut)}</small>` : ''}</span></div>`;
    return `<div class="schr f-${x.f}"><span class="t">${esc(m.t)}<small>${esc(kortDag(m))}</small></span><span class="mi"><span class="sl">${esc(x.namn)}</span><strong>${esc(m.mot)}</strong><small>${esc(m.hall)}${h ? ', ' + esc(h.adr) : ''}</small>${h && harAvst(h) ? `<small><b>${avst(h)}</b></small>` : ''}${livePill(m)}</span>${liveStall(m)}${x.f === 'eg' && !liveNu(m) ? schSam(m.t) : ''}<span class="kknapp">${h ? `<button type="button" data-khall="${esc(h.n)}">Visa på kartan</button>${vagLank(h)}` : 'Hallen finns inte på kartan.'}</span></div>`;
  }).join('');
}
let karHall = null, karAlla = false; // vald hall visas i en ruta i kartans kant, kartan flyttar sig inte
function karRuta() {
  const el = $('#khall'), h = karHall; if (!el) return;
  document.querySelectorAll('.knal.vald').forEach((x) => x.classList.remove('vald'));
  el.hidden = !h; if (!h) return;
  const v = schLag(), M = v.flatMap((x) => x.l.m.filter((m) => m.h == null && hallen(m.hall) === h).map((m) => [x, m])).sort((a, b) => (a[1].d + a[1].t).localeCompare(b[1].d + b[1].t));
  const rad = ([x, m]) => `<b>${esc(kortDag(m))} ${esc(m.t)}</b> ${esc(x.namn)} mot ${esc(m.mot)}`, sy = el.querySelector('ul')?.scrollTop || 0;
  el.innerHTML = `<button type="button" class="kx" data-kx aria-label="Stäng">×</button><b class="kph">${esc(h.n)}</b><span>${esc(h.adr)}</span>${harAvst(h) ? `<span>${avst(h)}</span>` : ''}
    ${h.bo ? '' : karAlla && M.length > 1 ? `<ul tabindex="0" aria-label="Matcher i hallen">${M.map((r) => `<li>${rad(r)}</li>`).join('')}</ul>` : `<span class="kn">${M.length ? 'Nästa: ' + rad(M[0]) : `${v.length === 1 ? esc(v[0].namn) + ' har' : 'Högsbolagen har'} inga inlagda matcher kvar här.`}</span>`}
    <span class="kknapp">${vagLank(h)}${M.length > 1 ? `<button type="button" data-kalla>${karAlla ? 'Visa färre' : `Alla matcher (${M.length})`}</button>` : ''}</span>`;
  if (karAlla) { const u = el.querySelector('ul'); if (u) u.scrollTop = sy; }
  if (h.mk && h.mk.getElement()) h.mk.getElement().classList.add('vald');
  // ligger hallen i kartans nedre del läggs rutan överst i stället
  if (karta) el.classList.toggle('upp', karta.latLngToContainerPoint([h.la, h.ln]).y > karta.getSize().y * .55);
}
function karNalar() {
  if (!karta) return;
  const v = schLag(), N = v.map((x) => [x, nasta(x)]).filter(([, m]) => m);
  const sig = schVal + N.map(([x, m]) => x.id + m.id + m.hall).join(); if (sig === karSig) return; karSig = sig;
  karLager.clearLayers();
  HALLAR.forEach((h) => {
    const nu = N.filter(([, m]) => hallen(m.hall) === h), sp = nu.length || v.some((x) => x.l.m.some((m) => m.h == null && hallen(m.hall) === h));
    const f = nu.length ? (nu.every(([x]) => x.f === nu[0][0].f) ? nu[0][0].f : 'eg') : '';
    const mk = L.marker([h.la, h.ln], {title: h.n, alt: h.n, keyboard: true, zIndexOffset: nu.length ? 1000 : sp ? 500 : h.n === 'Hedda Idrottshall' ? -500 : 0,
      icon: L.divIcon({className: 'knal' + (nu.length ? ' nu f-' + f : sp ? ' sp' : ''), iconSize: nu.length ? [34, 34] : [22, 22], html: '<i></i>'})}).on('click', () => { karAlla = false; karHall = h; karRuta(); });
    if (nu.length || sp) mk.bindTooltip(`<b>${esc(h.n)}</b>${nu.length ? '<br>' + nu.map(([x, m]) => `${esc(x.namn)} ${esc(kortDag(m))} ${esc(m.t)}`).join('<br>') : ''}`, {permanent: true, direction: nu.length ? 'right' : 'bottom', offset: nu.length ? [16, 0] : [0, 8], className: 'knamn' + (nu.length ? ' nu' : '')});
    h.mk = mk; mk.addTo(karLager);
  });
  if (karBo) karBo.mk = L.marker([karBo.la, karBo.ln], {title: karBo.n, alt: karBo.n, zIndexOffset: 1500, icon: L.divIcon({className: 'khus', iconSize: [46, 49], iconAnchor: [23, 3], html: HUS})}).on('click', () => { karAlla = false; karHall = karBo; karRuta(); }).addTo(karLager);
}
async function showKarta() {
  $('#cuplead').innerHTML = '<b>Karta</b> över hallarna';
  $('#cupsub').textContent = 'Välj lag för att se var nästa match spelas.';
  const kn = (id, t, f) => `<button data-sch="${id}" class="${f ? 'f-' + f : ''}" aria-pressed="${id === schVal}">${f ? '<i></i>' : ''}${esc(t)}</button>`; schLag();
  const val = `${kn('', 'Alla lag')}${kn('egna', 'Våra lag', 'eg')}${SCHL.map((x) => kn(x.id, x.namn, x.f)).join('')}`;
  if ($('#karta')) { $('#schv').innerHTML = val; karNalar(); karInfo(); karRuta(); return; }
  $('#cupt').innerHTML = `<div class="schv" role="group" aria-label="Välj lag" id="schv">${val}</div>
    <div class="grid"><div class="card w kkort"><div class="kwrap"><div id="karta" role="region" aria-label="Karta över hallarna"><p class="note">Kartan laddas.</p></div><div id="khall" role="region" aria-label="Vald hall" hidden></div></div><div class="kunder"><button type="button" id="karjag">Visa var jag är</button><span class="kforkl"><span><i class="nu"></i>Nästa match</span><span><i class="sp"></i>Senare matcher</span><span><i></i>Övriga hallar i cupen</span></span></div><p class="note" id="kartext" role="status" hidden></p></div>
    <div class="card w"><h2>Nästa match</h2><div id="karinfo"></div></div></div><p class="note" style="margin-top:14px">Din position används bara i din telefon och skickas inte till F13-sidan. Kartan bygger på OpenStreetMap.</p>`;
  karInfo();
  let ny = ''; try { ny = localStorage.getItem('lundaspelen-boende') || ''; } catch (e) {} if (ny && !karBo) karLasUpp(ny);
  try { await karLadda(); } catch (e) { if ($('#karta')) $('#karta').innerHTML = '<p class="note">Kartan kunde inte laddas. Kontrollera uppkopplingen och ladda om sidan.</p>'; return; }
  if (!$('#karta') || karta) return;
  $('#karta').innerHTML = ''; karSig = '';
  karta = L.map('karta', {scrollWheelZoom: false, attributionControl: false}).setView([55.705, 13.195], 13);
  karBotten(); karta.on('click', () => { karHall = null; karRuta(); });
  L.control.attribution({prefix: false}).addTo(karta);
  karLager = L.layerGroup().addTo(karta); karNalar(); karPassa();
  try { if ((await navigator.permissions.query({name: 'geolocation'})).state === 'granted' && karta) karFoljMig(); } catch (e) {}
}
document.addEventListener('click', (e) => {
  if (e.target.closest('#karjag')) { karFoljMig(); return; }
  const b = e.target.closest('[data-khall]'), h = b && HALLAR.find((x) => x.n === b.dataset.khall);
  if (h && karta && h.mk) { $('#karta').scrollIntoView({block: 'center'}); karta.setView([h.la, h.ln], 16, {animate: false}); karAlla = false; karHall = h; karRuta(); }
  if (e.target.closest('[data-kx]')) { karHall = null; karRuta(); }
  if (e.target.closest('[data-kalla]')) { karAlla = !karAlla; karRuta(); $('[data-kalla]').focus({preventScroll: true}); }
});
"""
CSS = r"""  .kkort{padding:0;overflow:hidden}#karta{height:min(62vh,520px);min-height:340px;background:var(--line);z-index:0;font:inherit}#karta>p{padding:16px}
  .kunder{display:flex;flex-wrap:wrap;gap:10px 16px;align-items:center;padding:12px 14px}#kartext{padding:0 14px 12px;margin:0}
  #karjag,.kknapp button,.kvag{font-family:var(--hd);font-weight:700;font-size:17px;min-height:44px;padding:6px 16px;border-radius:999px;border:0;cursor:pointer;background:#1862c6;color:#fff!important;text-decoration:none;display:inline-flex;align-items:center}
  .kknapp{grid-column:1/-1;display:flex;flex-wrap:wrap;gap:8px;margin-top:6px}.kknapp button{background:none;color:var(--ink)!important;border:2px solid var(--line)}
  .kknapp button,.kknapp .kvag{font-size:16px;padding:6px 12px;white-space:nowrap}#cupy{gap:6px}#cupy a{font-size:16px;padding:9px 10px}
  .kforkl{display:flex;flex-wrap:wrap;gap:4px 14px;font-size:13px;color:var(--mut)}.kforkl span{display:inline-flex;align-items:center;gap:6px}.kforkl i{width:13px;height:13px;border-radius:50%;background:#77777f;border:2px solid #fff;box-shadow:0 0 0 1px #0005}.kforkl i.sp{background:#141416}.kforkl i.nu{background:#d42222}
  .knal i{display:block;width:16px;height:16px;margin:3px;border-radius:50%;background:#77777f;border:2px solid #fff;box-shadow:0 1px 4px #0008}.knal.sp i{background:#141416}.knal.nu i{width:28px;height:28px;background:var(--f);border-width:4px}
  #karta .leaflet-control-attribution{font-size:10px;background:var(--card);color:var(--mut)}#karta .leaflet-control-attribution a{color:var(--mut)}#karta .leaflet-control-zoom a{background:var(--card);color:var(--red);border-color:var(--line)}
  .khus svg{width:46px!important;height:49px!important;filter:drop-shadow(0 1px 3px #0007)}
  .kjag{border-radius:50%;background:#1d7bff;border:3px solid #fff;box-shadow:0 0 0 2px #1d7bff66,0 1px 5px #0008}
  .leaflet-tooltip.knamn{background:#ffffffe8;color:#141416;border:0;border-radius:6px;padding:2px 7px;font-size:12px;line-height:1.35;box-shadow:0 1px 3px #0004}.leaflet-tooltip.knamn::before{display:none}.leaflet-tooltip.knamn.nu{background:#fff;font-size:13px}
  .kwrap{position:relative}#khall{position:absolute;z-index:1;left:10px;right:10px;bottom:24px;max-width:420px;background:var(--card);color:var(--ink);border-radius:10px;border-top:4px solid var(--red);box-shadow:0 2px 12px #0005;padding:10px 14px 12px;font-size:14px;line-height:1.4}#khall.upp{bottom:auto;top:10px;left:56px}#khall>span{display:block}#khall .kph{display:block;font-family:var(--hd);font-size:21px;line-height:1.1;padding-right:36px}#khall .kn{margin-top:6px}#khall .kknapp{display:flex;margin-top:10px}#khall ul{margin:8px 0 0;padding:0;list-style:none;max-height:150px;overflow:auto;overscroll-behavior:contain;border-top:1px solid var(--line)}#khall li{padding:6px 0;border-bottom:1px solid var(--line)}#khall .kx{position:absolute;top:0;right:0;width:44px;height:44px;border:0;background:none;color:var(--mut);font-size:26px;cursor:pointer}.knal.vald i{box-shadow:0 0 0 4px #e42b2b55,0 1px 4px #0008}
  .schr .t small{font-family:var(--bd,inherit);font-weight:400;margin-top:4px}
"""
R = [
 ("  .cupbk{display:inline-block;", CSS + "  .cupbk{display:inline-block;"),
 ("function showCup([, y, nr, mn]) {\n  const sch = y === 'schema',", JS + "function showCup([, y, nr, mn]) {\n  const kar = y === 'karta', sch = y === 'schema',"),
 ("  curView = 'cup';\n  ['sasong'", "  curView = 'cup'; if (!kar) karBort();\n  ['sasong'"),
 (">Schema</a>` + CUP.map(", ">Schema</a><a href=\"#lundaspelen-karta\"${kar ? ' aria-current=\"page\"' : ''}>Karta</a>` + CUP.map("),
 ("${x === c && !sch ? ' aria-current", "${x === c && !sch && !kar ? ' aria-current"),
 ("document.title = 'Schema, Lundaspelen 2027'; showSchema(); return; }", "document.title = 'Schema, Lundaspelen 2027'; showSchema(); return; }\n  if (kar) { $('#cupp').textContent = 'Lundaspelen 2027 · Lund, 2–5 januari'; document.title = 'Karta, Lundaspelen 2027'; if (nr) { history.replaceState(null, '', '#lundaspelen-karta'); karLasUpp(nr); } showKarta(); return; }"),
 ("  showSchema(); $('#schv [aria-pressed=true]').focus({preventScroll: true});\n", "  if ($('#karta')) { showKarta(); karPassa(); } else showSchema(); $('#schv [aria-pressed=true]').focus({preventScroll: true});\n"),
 ("  cupChrome(false); if (!ledAll)", "  karBort(); cupChrome(false); if (!ledAll)"),
]
for a, b in R:
    assert p.count(a) == 1, (p.count(a), a[:90]); p = p.replace(a, b)
open(F, 'w', encoding='utf-8').write(p); print('ok')
