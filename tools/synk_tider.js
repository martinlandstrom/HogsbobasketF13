// tillfällig undersökning, bara på grenen prov-cupdata. Namn maskeras.
const B = 'https://lundaspelenbasketball.cupmanager.net';
const ren = (s) => s.replace(/(Nr\.? ?\d+)([ -]+|\s*\()\p{Lu}[^<()]*?(?=\)|\s+(?:made|gjorde|i |in ))/gu, '$1$2<namn>');
(async () => {
  for (const u of ['/2027,en,mobile/result/live/89938455', '/2027,sv,mobile/result/live/89938455']) {
    const r = await fetch(B + u + '?a=' + Date.now()), h = await r.text(); console.log('SIDA', u, r.status, h.length, 'mål:', (h.match(/point goal|poängare|gjorde|poängs/g) || []).length);
    const t = h.replace(/<script[\s\S]*?<\/script>/g, '').replace(/\n\s*/g, ' '), i = t.search(/Match events|Matchhändelser|made a|Nr\. ?\d/); console.log('HTML', ren(t.slice(Math.max(0, i - 200), i + 3500)).replace(/\p{Lu}\p{Ll}+ \p{Lu}[\p{Ll}-]+/gu, '<n>'));
    const sk = [...h.matchAll(/<script[^>]*src="([^"]+)"/g)].map((m) => m[1]); console.log('SKRIPT', sk.join(' ').slice(0, 500));
  }
  process.exit(1);
})();
