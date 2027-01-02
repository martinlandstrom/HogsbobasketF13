// Körs av GitHub. Hämtar resultat och matchlogg för Högsbolagens startade matcher till matcher-2027.json i grenen synk.
// Motståndares namn sparas aldrig, våra spelare bara som förnamn och initial.
const fs = require('fs'), {LAG} = require('../lib/lundaspelen-tider.js');
const [F, T] = process.argv.slice(2), test = (process.env.TEST_IDS || '').split(/[ ,]+/).filter((x) => /^\d+$/.test(x));
const kort = (n) => { const p = String(n).trim().split(/\s+/); return p.length > 1 ? `${p[0]} ${p[p.length - 1][0].toUpperCase()}.` : p[0]; };
const rens = (x) => String(x ?? '').replace(/[;\r\n]/g, ' ').trim();
async function hamta(id) {
  const q = `Match({id:${id}}){away:{team:{}},home:{team:{}},result:{},feed:{events:[{}]}}`;
  const r = await fetch('https://lundaspelenbasketball.cupmanager.net/rest/results_api/call?call=' + encodeURIComponent(q) + '&lang=sv&nc=' + Date.now(), {signal: AbortSignal.timeout(20000)});
  const j = await r.json().catch(() => null); if (!j || !j.responses) throw new Error(`HTTP ${r.status} för ${id}`);
  const E = Object.entries(j.responses).map(([k, v]) => [k, v && v.entity]).filter(([, e]) => e);
  const namn = (s) => { const a = (E.find(([k]) => k.startsWith(`MatchActor({actor:"${s}"`) && k.includes(id)) || [])[1]; const t = a && E.find(([k]) => k === `Team({id:${a.id}})`); return {id: a ? a.id : null, n: t && t[1].name ? t[1].name.fullName || '' : ''}; };
  const h = namn('home'), b = namn('away'), M = (E.find(([k]) => k === `Match({id:${id}})`) || [])[1] || {}, res = (E.find(([k]) => /result/i.test(k) && k.includes(id)) || [])[1] || {};
  const sida = /Högsbo/.test(h.n) ? 'home' : /Högsbo/.test(b.n) ? 'away' : null;
  const typer = {}; E.forEach(([k, e]) => { if (k.startsWith('MatchEvent(')) typer[e.__typename] = (typer[e.__typename] || 0) + 1; });
  const rader = E.filter(([k, e]) => k.startsWith('MatchEvent(') && /MatchGoal|Foul|Timeout/.test(e.__typename)).map(([, e]) => e).sort((x, y) => x.id - y.id)
    .map((e) => [e.id, e.period, e.relativeTime, e.__typename, e.side, e.value, e.homeScore, e.awayScore, e.playerNr, e.side === sida && e.playerName ? kort(e.playerName) : '', e.foulType].map(rens).join(';'));
  return {id: String(id), klar: M.finished === true, sida, hemma: h.n, borta: b.n, res: res.homeGoals == null ? '' : `${res.homeGoals}-${res.awayGoals}`, typer, per: (res.periodScores || []).map((p) => `${p.homeGoals}-${p.awayGoals}`), rader};
}
(async () => {
  if (test.length) { for (const id of test) console.log('TEST ' + JSON.stringify(await hamta(id))); return; }
  const lag = JSON.parse(fs.readFileSync(T, 'utf8')).lag, ut = fs.existsSync(F) ? JSON.parse(fs.readFileSync(F, 'utf8')) : {};
  const nu = new Intl.DateTimeFormat('sv-SE', {timeZone: 'Europe/Stockholm', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit'}).format(new Date());
  let fel = 0;
  for (const [lid, l] of Object.entries(lag)) for (const m of l.m.filter((x) => `${x.d} ${x.t}` <= nu)) {
    try { const r = await hamta(m.id); if (!r.sida) continue; r.lag = Object.keys(LAG).includes(lid) ? LAG[lid] : lid; if (!/^GU14/.test(r.lag)) r.rader = []; ut[m.id] = r; console.log(r.lag, m.id, r.klar ? 'klar' : 'pågår', r.res, r.rader.length); }
    catch (e) { fel++; console.error('fel:', e.message); }
  }
  fs.writeFileSync(F, JSON.stringify(ut, null, 1)); if (fel) process.exit(1);
})().catch((e) => { console.error('fel:', e.message); process.exit(1); });
