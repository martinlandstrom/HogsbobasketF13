// tillfällig undersökning, bara på grenen prov-cupdata.
(async () => {
  const B = 'https://lundaspelenbasketball.cupmanager.net', h = await (await fetch(B + '/2027,sv,mobile/result/live/89938455')).text();
  const ix = (s, re, a, b, n, tag) => { let c = 0; for (const m of s.matchAll(re)) { if (c++ >= n) break; console.log(tag, s.slice(Math.max(0, m.index - a), m.index + b).replace(/\s+/g, ' ')); } };
  ix(h, /ng-controller|ng-init|goal|event in|89938455/gi, 150, 400, 14, 'SIDA');
  for (const n of ['Base', 'Mobile']) { const js = await (await fetch(`https://static.cupmanager.net/js/${n}.js?v=13795`)).text(); console.log('FIL', n, js.length); ix(js, /\$resource\(|\/rest\/|\$http|EventSource|WebSocket|firebase|longpoll|liveUrl/gi, 100, 350, 25, 'JS ' + n); ix(js, /MatchGoal|homeScore|relativeTime/g, 150, 300, 6, 'MÅL ' + n); }
  process.exit(1);
})();
