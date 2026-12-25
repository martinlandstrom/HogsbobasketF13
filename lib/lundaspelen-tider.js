// Tider, hallar, slutspel och grupptabell från Lundaspelens cupsystem. Används både av sidan och av synken på GitHub.
(function (rot) {
  const LAG = {88053272: 'GU14 lag 1', 88053276: 'GU14 lag 2', 89853298: 'GU14 lag 3', 88053264: 'GU13 lag 1', 88053268: 'GU13 lag 2', 88053260: 'BU14'};
  const url = (q) => 'https://lundaspelenbasketball.cupmanager.net/rest/results_api/call?call=' + encodeURIComponent(q) + '&lang=sv&nc=' + Date.now() + Math.random();
  const namn = (x) => x && x.name ? x.name.sv || x.name.en || '' : '';
  const fmt = new Intl.DateTimeFormat('sv-SE', {timeZone: 'Europe/Stockholm', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit'});
  const runda = (s) => ({'1/16 Final': 'sextondelsfinal', '1/8 Final': 'åttondelsfinal', '1/4 Final': 'kvartsfinal', 'Semi final': 'semifinal', Semifinal: 'semifinal', Final: 'final'}[s] || s.toLowerCase());
  function tolka(resp, id) {
    const hit = (r) => { const v = r && resp[r.href]; return v ? v.entity : null; }, T = resp[`Team({id:${id}})$matches`];
    if (!T) throw new Error('svar saknas för lag ' + id);
    const m = T.entity.map(hit).filter((x) => x && x.isScheduled !== false && x.start).map((x) => {
      const h = hit(x.home), a = hit(x.away), mot = h && h.id === +id ? a : h, div = namn(hit(x.division)), rn = namn(hit(x.roundName)), [d, t] = fmt.format(x.start).split(' ');
      const sl = /^Playoff ([A-D])/.exec(div), arena = hit(x.arena);
      return {id: String(x.id), d, t, hall: arena ? arena.completeName : '', mot: namn(mot) || 'Motståndare inte klar', steg: sl ? `${sl[1]}-slutspel, ${runda(rn)}` : div};
    }).sort((x, y) => (x.d + x.t).localeCompare(y.d + y.t));
    const tb = Object.keys(resp).filter((k) => /^Division\(\{id:\d+\}\)\$table$/.test(k)).map((k) => resp[k].entity).filter((e) => e && e.rows && e.rows.some((r) => r.team && r.team.href === `Team({id:${id}})`))
      .map((e) => e.rows.map((r) => [namn(r), r.won, r.lost, Math.abs(r.goalsWon), Math.abs(r.goalsLost), r.points].join('|')))[0] || [];
    const st = (resp[`Team({id:${id}})$statistics`] || {}).entity, trupp = ((st && st.players) || []).filter((x) => x.name).map((x) => [x.shirtNr, x.name]).sort((a, b) => a[0] - b[0]);
    return {m, tb, trupp};
  }
  async function hamta(id) {
    const r = await fetch(url(`Team({id:${id}}){matches:[{arena:{},home:{},away:{},roundName:{},division:{}}],divisions:[{table:{}}],statistics:{}}`), {credentials: 'omit', signal: AbortSignal.timeout(20000)});
    // Slutspel saknar tabell och ger då status 400 fast matcherna finns med, så innehållet avgör.
    const j = await r.json().catch(() => null);
    if (!j || !j.responses) throw new Error('HTTP ' + r.status);
    return tolka(j.responses, id);
  }
  const allt = async () => { const ut = {}; await Promise.all(Object.keys(LAG).map(async (id) => { ut[id] = await hamta(id); })); return ut; };
  const X = {LAG, tolka, hamta, allt};
  if (typeof module !== 'undefined') module.exports = X; else rot.CupTider = X;
})(typeof window !== 'undefined' ? window : globalThis);
