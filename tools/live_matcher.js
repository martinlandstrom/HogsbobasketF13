// Körs av GitHub under cupens matchdagar. Läser pågående matcher var 10:e sekund och sparar i grenen live (ett enda commit som skrivs över).
// Sidan kan inte läsa cupens livesida direkt från webbläsaren, därför går det via grenen. Inga motståndarnamn, våra spelare som förnamn och initial.
const fs = require('fs'), {execSync} = require('child_process'), {LAG, allt} = require('../lib/lundaspelen-tider.js'), {info, rader, vem} = require('./synk_matcher.js');
const DIR = process.argv[2], F = DIR + '/matcher.json', T0 = Date.now(), MAX = 5.5 * 36e5, vila = (ms) => new Promise((r) => setTimeout(r, ms));
const sh = (c) => execSync(c, {cwd: DIR, stdio: 'pipe'}).toString();
const ut = fs.existsSync(F) ? JSON.parse(fs.readFileSync(F, 'utf8')) : {m: {}}, sidor = {};
function lage(j, sida, eg) {
  const mal = j.events.filter((e) => /Goal/.test(e.class || '')).sort((a, b) => a.homeScore + a.awayScore - b.homeScore - b.awayScore);
  const sst = j.events.filter((e) => /^(Start|Stop)/.test(e.class || '')).pop(), hs = j.home.score || 0, as = j.away.score || 0, H = sida === 'home';
  let a = 0, b = 0, hel = true; mal.forEach((e) => { if (e.actor === 'home') a += e.value; else b += e.value; if (a !== e.homeScore || b !== e.awayScore) hel = false; }); if (a !== hs || b !== as) hel = false;
  const q = Math.max(0, ...j.events.map((e) => e.period || 0)), slut = !!j.state._finished, sp = {};
  const tid = [], R = rader(j, eg ? sida : null).map((x) => x.split(';')), ev = [0, 1].map((p) => {
    const L = R.filter((r) => Math.min(+r[1], 1) === p), G = L.filter((r) => r[3] === 'MatchGoal').sort((x, y) => +x[6] + +x[7] - x0(y));
    L.filter((r) => r[3] !== 'MatchGoal').sort((x, y) => x[2] - y[2]).forEach((f) => { const i = G.findIndex((g) => +g[2] > +f[2]); G.splice(i < 0 ? G.length : i, 0, f); });
    const stopp = j.events.filter((e) => /^Stop/.test(e.class || '') && Math.min(e.period || 0, 1) === p).pop();
    tid.push(G.map((r) => Math.round(r[2] / 1000)).join(' ') + '/' + (stopp && (slut || p < q || stopp.time >= 1100000) ? Math.round(stopp.time / 1000) : ''));
    return G.map((r) => { const s = r[4] === sida ? 'h' : 'a', nr = r[8] || 'x'; if (s === 'h' && nr !== 'x' && r[9]) sp[nr] = r[9]; return r[3] === 'MatchGoal' ? s + r[5] + nr : r[3] === 'MatchTimeout' ? s + 'Tx' : s + 'F' + nr + ({technical: 't', unsportsmanlike: 'u'}[r[10]] || ''); }).join(' '); }).join(' | ');
  const paus = !slut && sst && /^Stop/.test(sst.class) && (sst.period || 0) === 0 && sst.time >= 1100000;
  return {h: H ? hs : as, o: H ? as : hs, q, slut, start: !!sst || hs + as > 0, hel, n: j.events.filter((e) => /^(Start|Stop)$|Foul|Timeout/.test(e.class || '')).length, ev, tid: tid.join(' | '), sp, lage: paus ? 'Paus' : q > 1 ? 'Förlängning' : 'Halvlek ' + (q + 1)};
}
const x0 = (r) => +r[6] + +r[7];
function spara(text) {
  ut.s = ut.s || {}; fs.mkdirSync(DIR + '/s', {recursive: true});
  for (const [id, v] of Object.entries(ut.m)) if (v.ev && v.n !== undefined) { // en fil per ställning, de sex senaste ligger kvar
    const st = `${v.h}-${v.o}-${v.n}`, L = (ut.s[id] = (ut.s[id] || []).filter((x) => x !== st).concat(st));
    for (let n = 0; n < 8; n++) fs.writeFileSync(`${DIR}/s/${id}-${st}-${n}.json`, JSON.stringify({ev: v.ev, tid: v.tid, sp: v.sp, hel: v.hel}));
    while (L.length > 6) { const b = L.shift(); for (let n = 0; n < 8; n++) fs.rmSync(`${DIR}/s/${id}-${b}-${n}.json`, {force: true}); }
  }
  fs.writeFileSync(F, JSON.stringify(ut)); sh('git add -A'); sh(`git commit -q --amend --allow-empty -m "Live ${new Date().toISOString().slice(0, 19)}"`);
  for (let i = 0; i < 3; i++) { try { sh('git push -q -f origin HEAD:live'); console.log(text); return; } catch (e) { if (i === 2) console.error('push misslyckades'); } }
}
(async () => {
  let lag = null, last = 0, sist = '';
  while (Date.now() - T0 < MAX) {
    if (Date.now() - last > 12e5) { try { lag = await allt(); last = Date.now(); } catch (e) { console.error('schema:', e.message); } }
    if (!lag) { await vila(20000); continue; }
    const M = Object.entries(lag).flatMap(([k, l]) => l.m.map((m) => ({...m, eg: /^GU14/.test(LAG[k]), st: Date.parse(`${m.d}T${m.t}:00+01:00`)}))), nu = Date.now();
    const kvar = M.filter((m) => nu > m.st - 3e5 && !(ut.m[m.id] && ut.m[m.id].slut && ut.m[m.id].kollad) && nu < m.st + 3 * 36e5);
    await Promise.all(kvar.map(async (m) => {
      try {
        if (!sidor[m.id]) sidor[m.id] = (await vem(m.id)).sida; if (!sidor[m.id]) return;
        const v = lage(await info(m.id), sidor[m.id], m.eg), g = ut.m[m.id];
        if (v.slut) { v.slutTid = (g && g.slutTid) || nu; if (nu - v.slutTid > 6e5) v.kollad = true; } // läses tio minuter till efter slut, ifall något rättas
        ut.m[m.id] = v;
      } catch (e) { console.error(m.id, e.message); }
    }));
    const sig = JSON.stringify(ut.m); if (sig !== sist) { ut.tid = Date.now(); spara(kvar.map((m) => { const v = ut.m[m.id]; return v ? `${m.id} ${v.h}-${v.o} ${v.slut ? 'slut' : v.lage}${m.eg ? (v.hel ? '' : ' EJ HEL') : ''}` : m.id + ' väntar'; }).join(', ')); sist = sig; }
    const igen = M.some((m) => m.st > nu - 3 * 36e5 && m.st < nu + 14 * 36e5 && !(ut.m[m.id] && ut.m[m.id].kollad)); if (!igen) { console.log('inga fler matcher i dag'); return; }
    await vila(kvar.length ? Math.max(1000, 10000 - (Date.now() - nu)) : 60000);
  }
  fs.appendFileSync(process.env.GITHUB_OUTPUT || '/dev/null', 'igen=1\n');
})();
