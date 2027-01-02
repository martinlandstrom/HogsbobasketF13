// tillfällig undersökning, bara på grenen prov-cupdata. Namn maskeras.
(async () => {
  const B = 'https://lundaspelenbasketball.cupmanager.net', O = {headers: {Origin: 'https://martinlandstrom.github.io'}};
  const nm = (s) => s.replace(/((?:person|player)Name"?\s*:\s*)"[^"]*"/gi, '$1"N"');
  const h = await (await fetch(B + '/2027,sv,mobile/result/live/89938455')).text(), i = h.indexOf('var match = {');
  console.log('SIDA', nm(h.slice(i, i + 3800)).replace(/\s+/g, ' '));
  for (const m of [...h.matchAll(/getParts(?:Base)?Url[\s\S]{0,300}/g)].slice(0, 3)) console.log('PARTS', m[0].replace(/\s+/g, ' '));
  for (const n of ['Base', 'Mobile']) { const js = await (await fetch(`https://static.cupmanager.net/js/${n}.js?v=13795`)).text(); for (const m of [...js.matchAll(/getParts(?:Base)?Url=|getParts(?:Base)?Url:/g)]) console.log('PARTS', js.slice(m.index - 50, m.index + 300)); }
  for (const u of ['/2027,sv,mobile/parts/liveviewer_matchinfo/89938455', '/parts/liveviewer_matchinfo/89938455', '/2027,sv/parts/liveviewer_matchinfo/89938455', '/2027,sv,mobile/result/live/89938455', '/2027,sv,mobile/parts/liveviewer_matchinfo/89938408']) {
    const r = await fetch(B + u + '?nc=' + Date.now(), O), t = await r.text(); console.log('URL', u, r.status, r.headers.get('content-type'), 'CORS', r.headers.get('access-control-allow-origin'), t.length, /live\/8/.test(u) ? '' : nm(t).slice(0, 2600).replace(/\s+/g, ' '));
  }
  process.exit(1);
})();
