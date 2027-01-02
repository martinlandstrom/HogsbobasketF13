// Körs av GitHub. Hämtar resultat och matchlogg för Högsbolagens startade matcher till matcher-2027.json i grenen synk.
// Motståndares namn sparas aldrig, våra spelare bara som förnamn och initial.
const fs = require('fs'), {LAG} = require('../lib/lundaspelen-tider.js');
const [F, T] = process.argv.slice(2), test = (process.env.TEST_IDS || '').split(/[ ,]+/).filter((x) => /^\d+$/.test(x));
const kort = (n) => { const p = String(n).trim().split(/\s+/); return p.length > 1 ? `${p[0]} ${p[p.length - 1][0].toUpperCase()}.` : p[0]; };
const rens = (x) => String(x ?? '').replace(/[;\r\n]/g, ' ').trim();
const B = 'https://lundaspelenbasketball.cupmanager.net';
// Cupens livesida: varje händelse, även när målen är dolda i results_api.
async function info(id) {
  const r = await fetch(`${B}/parts/liveviewer_matchinfo/${id}?nc=${Date.now()}`, {signal: AbortSignal.timeout(15000)});
  const j = await r.json().catch(() => null); if (!j || !j.events) throw new Error(`HTTP ${r.status} för ${id}`);
  return j;
}
const foul = (e) => String(e.playerFoulType || e.leaderFoulType || 'personal').toLowerCase();
function rader(j, sida) { // samma rader som tools/lundaspelen.py läser, motståndares namn tas bort
  return j.events.filter((e) => /Goal|Foul|Timeout/i.test(e.class || '')).map((e) => {
    const typ = /Timeout/i.test(e.class) ? 'MatchTimeout' : /Foul/i.test(e.class) ? 'MatchPlayerFoul' : 'MatchGoal', mal = typ === 'MatchGoal';
    return [e.id, e.period || 0, e.time, typ, e.actor, mal ? e.value : '', mal ? e.homeScore : '', mal ? e.awayScore : '', e.shirtNr || '', e.actor === sida && e.playerName ? kort(e.playerName) : '', typ === 'MatchPlayerFoul' ? foul(e) : ''].map(rens).join(';'); });
}
async function vem(id) { // vilken sida Högsbo spelar på
  const q = `Match({id:${id}}){away:{team:{}},home:{team:{}}}`;
  const r = await fetch(B + '/rest/results_api/call?call=' + encodeURIComponent(q) + '&lang=sv&nc=' + Date.now(), {signal: AbortSignal.timeout(20000)});
  const j = await r.json().catch(() => null); if (!j || !j.responses) throw new Error(`HTTP ${r.status} för ${id}`);
  const E = Object.entries(j.responses).map(([k, v]) => [k, v && v.entity]).filter(([, e]) => e);
  const namn = (s) => { const a = (E.find(([k]) => k.startsWith(`MatchActor({actor:"${s}"`) && k.includes(id)) || [])[1], t = a && E.find(([k]) => k === `Team({id:${a.id}})`); return t && t[1].name ? t[1].name.fullName || '' : ''; };
  const h = namn('home'), b = namn('away'); return {sida: /Högsbo/.test(h) ? 'home' : /Högsbo/.test(b) ? 'away' : null, hemma: h, borta: b};
}
async function hamta(id) {
  const [v, j] = await Promise.all([vem(id), info(id)]), klasser = {};
  j.events.forEach((e) => { klasser[e.class + '/' + (e.period || 0)] = (klasser[e.class + '/' + (e.period || 0)] || 0) + 1; });
  const start = !!(j.state && (j.state.live || j.state._finished));
  return {id: String(id), klar: !!(j.state && j.state._finished), ...v, res: start ? `${j.home.score || 0}-${j.away.score || 0}` : '', klasser, stopp: [0, 1].map((p) => { const e = j.events.filter((x) => x.class === 'Stop' && Math.min(x.period || 0, 1) === p).pop(); return e ? Math.round(e.time / 1000) : ''; }), rader: rader(j, v.sida)};
}
// Samma nyckel räknad ur båda källorna (webbläsaren använder results_api, grenen live använder livesidan)
async function nyckel(id) {
  const q = `Match({id:${id}}){away:{},home:{},result:{},feed:{events:[{}]}}`;
  const [j, r] = await Promise.all([info(id), fetch(B + '/rest/results_api/call?call=' + encodeURIComponent(q) + '&lang=sv&nc=' + Date.now()).then((x) => x.json())]);
  const E = Object.values(r.responses || {}).map((x) => x && x.entity).filter(Boolean), R = E.find((e) => e.__typename === 'MatchResult') || {};
  return `livesidan ${j.home.score || 0}-${j.away.score || 0}-${j.events.filter((e) => /^(Start|Stop)$|Foul|Timeout/.test(e.class || '')).length} results_api ${R.homeGoals || 0}-${R.awayGoals || 0}-${E.filter((e) => /^Match(Start|Stop)$|^Match.*(Foul|Timeout)/.test(e.__typename || '')).length}`;
}
module.exports = {info, rader, vem};
if (require.main === module) (async () => {
  if (test.length) { for (const id of test) { console.log('TEST ' + JSON.stringify(await hamta(id))); console.log('NYCKEL ' + id + ' ' + await nyckel(id)); }; return; }
  const lag = JSON.parse(fs.readFileSync(T, 'utf8')).lag, ut = fs.existsSync(F) ? JSON.parse(fs.readFileSync(F, 'utf8')) : {};
  const nu = new Intl.DateTimeFormat('sv-SE', {timeZone: 'Europe/Stockholm', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit'}).format(new Date());
  let fel = 0;
  for (const [lid, l] of Object.entries(lag)) for (const m of l.m.filter((x) => `${x.d} ${x.t}` <= nu)) {
    try { const r = await hamta(m.id); if (!r.sida) continue; r.lag = Object.keys(LAG).includes(lid) ? LAG[lid] : lid; if (!/^GU14/.test(r.lag)) r.rader = r.rader.map((x) => { const f = x.split(';'); f[9] = ''; return f.join(';'); }); /* namn bara för våra egna lag */ ut[m.id] = r; console.log(r.lag, m.id, r.klar ? 'klar' : 'pågår', r.res, r.rader.length); }
    catch (e) { fel++; console.error('fel:', e.message); }
  }
  fs.writeFileSync(F, JSON.stringify(ut, null, 1)); if (fel) process.exit(1);
})().catch((e) => { console.error('fel:', e.message); process.exit(1); });
