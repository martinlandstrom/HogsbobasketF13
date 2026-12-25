// Körs av GitHub var 30:e minut under cupen. Skriver lundaspelen-2027.json bara om något ändrats.
const fs = require('fs'), {allt} = require('../lib/lundaspelen-tider.js'), F = process.argv[2];
allt().then((lag) => {
  Object.values(lag).forEach((l) => { delete l.trupp; }); // fullständiga namn ska inte sparas i repot
  const n = Object.values(lag).map((l) => l.m.length); console.log('matcher per lag', n.join(' '));
  if (n.some((x) => x < 4)) throw new Error('för få matcher, sparar inget');
  const gammal = fs.existsSync(F) ? JSON.parse(fs.readFileSync(F, 'utf8')) : {};
  if (JSON.stringify(gammal.lag) === JSON.stringify(lag)) return console.log('oförändrat');
  fs.writeFileSync(F, JSON.stringify({andrad: new Date().toISOString(), lag}, null, 1)); console.log('sparat');
}).catch((e) => { console.error('fel:', e.message); process.exit(1); });
