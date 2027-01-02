// tillfällig undersökning, bara på grenen prov-cupdata. Skriver struktur, aldrig namn.
const NAMN = /name|comment|text|title|description|url|href|photo|image/i;
const mask = (v, k) => typeof v === 'string' ? (NAMN.test(k) && k !== '__typename' ? '<' + v.replace(/\p{Lu}\p{L}*/gu, 'X').slice(0, 80) + '>' : v.slice(0, 60)) : Array.isArray(v) ? [v.length, ...v.slice(0, 2).map((x) => mask(x, k))] : v && typeof v === 'object' ? Object.fromEntries(Object.entries(v).map(([a, b]) => [a, mask(b, a)])) : v;
const call = async (q) => { const r = await fetch('https://lundaspelenbasketball.cupmanager.net/rest/results_api/call?call=' + encodeURIComponent(q) + '&lang=sv&nc=' + Date.now()); const j = await r.json().catch(() => ({})); return [r.status, j]; };
(async () => {
  for (const q of ['Match({id:89938455}){away:{team:{}},home:{team:{}},result:{},feed:{events:[{}]},statistics:{}}', 'Match({id:74530433}){result:{},feed:{events:[{}]}}', 'Team({id:88053276}){statistics:{}}', 'Team({id:72458871}){statistics:{}}']) {
    const [st, j] = await call(q); console.log('\nFRÅGA', q, st, j.responses ? '' : JSON.stringify(mask(j, 'x')).slice(0, 600));
    const ev = {};
    for (const [k, v] of Object.entries(j.responses || {})) { const e = v && v.entity; const t = (e && e.__typename) || k.replace(/\d+/g, '#'); ev[t] = (ev[t] || 0) + 1; if (ev[t] <= (/Comment|Start|Stop/.test(t) ? 8 : 2)) console.log('RAD', k.replace(/"[^"]*[A-ZÅÄÖ][^"]*"/g, '"X"'), JSON.stringify(mask(e, 'x')).slice(0, 900)); }
    console.log('ANTAL', JSON.stringify(ev));
  }
  process.exit(1);
})();
