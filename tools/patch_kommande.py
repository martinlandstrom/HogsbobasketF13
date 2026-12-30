"""Fliken Kommande matcher (#kommande) till vänster om Säsong, med en genomgång per match (#nasta-<slug>).
Ersätter NASTA-blocket från patch_nasta.py. Körs efter den. Idempotent. Så uppdateras innehållet: tools/KOMMANDE.md."""
import sys
F = sys.argv[1]; p = open(F, encoding='utf-8').read()
if 'patch_kommande' in p: print('redan'); sys.exit(0)
JS = r"""// ---- Kommande matcher (patch_kommande): våra siffror ur ALL, motståndarnas ur MOTST. Uppdateras enligt tools/KOMMANDE.md ----
const KOMPER = '30 dec 2026';
// res: [datum, motståndare, gjorda, insläppta, [[gjorda, insläppta] per kvart]] i tidsordning. sp: [nr, anmärkning, poäng per match (null = spelade inte)]
const MOTST = {
  vastervik: {namn: 'Västervik', lag: 'Västerviks IF', res: [['10 okt', 'Växjö Ravens', 51, 11, [[20, 6], [5, 5], [11, 0], [15, 0]]], ['10 okt', 'Marbo', 24, 66, [[6, 20], [4, 23], [10, 14], [4, 9]]], ['10 okt', 'Kvarnby', 38, 45, [[12, 10], [5, 16], [10, 10], [11, 9]]], ['21 nov', 'Kungsbacka', 44, 23, [[12, 3], [10, 4], [10, 6], [12, 10]]], ['21 nov', 'Ytterby', 44, 42, [[14, 13], [9, 8], [4, 10], [17, 11]]]],
    sp: [['22', 'nr 12 i oktober', [16, 2, 13, 10, 11]], ['9', '', [4, 6, 14, 8, 10]], ['13', '', [3, 4, 9, 12, 5]], ['7', '', [10, 1, 0, 2, 18]]]},
  kungsbacka: {namn: 'Kungsbacka', lag: 'Kungsbacka Basket', res: [['10 okt', 'Brahe', 21, 64, [[2, 16], [3, 18], [10, 13], [6, 17]]], ['10 okt', 'Ytterby', 30, 45, [[6, 16], [7, 12], [8, 8], [9, 9]]], ['21 nov', 'Västervik', 23, 44, [[3, 12], [4, 10], [6, 10], [10, 12]]], ['21 nov', 'Växjö Ravens', 56, 32, [[22, 4], [13, 7], [8, 14], [13, 7]]], ['22 nov', 'Marbo', 28, 73, [[3, 27], [12, 17], [7, 13], [6, 16]]]],
    sp: [['75', '', [6, 3, 4, 13, 2]], ['71', '', [2, 6, 2, 17, 0]], ['80', '', [3, 7, 8, 7, 2]], ['77', '', [0, 6, 0, 10, 2]]]},
  marbo: {namn: 'Marbo', lag: 'Marbo Basket', res: [['10 okt', 'Västervik', 66, 24, [[20, 6], [23, 4], [14, 10], [9, 4]]], ['10 okt', 'Kvarnby', 43, 33, [[10, 6], [15, 8], [8, 12], [10, 7]]], ['21 nov', 'Växjö Ravens', 87, 14, [[17, 6], [22, 4], [18, 2], [30, 2]]], ['22 nov', 'Kungsbacka', 73, 28, [[27, 3], [17, 12], [13, 7], [16, 6]]]],
    sp: [['22', 'nr 9 mot Växjö', [16, 2, 30, 16]], ['5', '', [9, 7, 22, 16]], ['2', '', [14, 10, 10, 19]], ['12', '', [8, 10, 10, 16]], ['10', '', [17, 10, 15, null]]]},
  ytterby: {namn: 'Ytterby', lag: 'Ytterby IS Basket', res: [['10 okt', 'Brahe', 20, 35, [[6, 2], [4, 8], [4, 14], [6, 11]]], ['10 okt', 'Alvesta', 24, 60, [[4, 12], [12, 13], [0, 16], [8, 19]]], ['10 okt', 'Kungsbacka', 45, 30, [[16, 6], [12, 7], [8, 8], [9, 9]]], ['21 nov', 'Växjö Ravens', 43, 11, [[3, 2], [10, 6], [13, 2], [17, 1]]], ['21 nov', 'Västervik', 42, 44, [[13, 14], [8, 9], [10, 4], [11, 17]]]],
    sp: [['22', '', [2, 8, 2, 12, 19]], ['21', '', [4, 6, 12, 7, 8]], ['19', '', [2, 4, 13, 6, 3]], ['24', '', [6, 0, 2, 6, 8]]]},
};
// lag: vårt lag i ALL. id: matchen i Profixio. En match försvinner ur listan två timmar efter start.
const KOMM = [
  {mot: 'vastervik', id: '32776211', lag: 'region', d: '2027-02-06', t: '12:30', hall: 'Sörgårdshallen',
    punkter: [['Andra kvarten är vår', 'Vi har vunnit den i alla fem matcherna, med 6,4 poäng i snitt. Går vi ut med samma energi igen kan vi skaffa oss ett försprång före paus.'],
      ['Sista kvarten är vår chans att växa', 'Här kan vi ta nästa steg. Västervik brukar avsluta starkt, så orkar vi hålla ihop spelet och kämpa om varje boll hela vägen har vi goda chanser även i en jämn match.'],
      ['Försvaret bär oss', 'Vi släpper bara in 31 poäng per match. När vi försvarar tillsammans blir det svårt för vilket lag som helst.'],
      ['Vår insats avgör', 'Lagen har lika många vinster i höst. Spelar vi vårt spel och vinner går vi om Västervik i tabellen.']],
    mote: 'Nr 22 har gjort minst 10 poäng i tre matcher i rad och nr 7 gjorde 18 senast. Hittar vi dem tidigt i försvaret och hjälper varandra tar vi bort mycket av deras spel. Nästan alla deras poäng kommer på tvåpoängare och straffar, så bra positioner och få onödiga fouls lönar sig för oss.'},
  {mot: 'kungsbacka', id: '32776213', lag: 'region', d: '2027-02-06', t: '16:00', hall: 'Sörgårdshallen',
    punkter: [['Full fart från start', 'Vi har vunnit första kvarten i fyra av fem matcher i Region. Kungsbacka har ofta fått jaga efter den, så med hög energi från första bollen kan vi sätta tonen direkt.'],
      ['Vi vet hur vi slår dem', 'Röd vann med 61–50 i november. I december fick Kungsbacka en bättre start och vann returen, så de första minuterna är vår chans att visa vad vi har lärt oss.'],
      ['Försvaret ger oss bollen', 'I Region släpper vi bara in 31 poäng per match. Pressar vi tillsammans och tar returerna får vi springa, och då blir vi svåra att stoppa.'],
      ['Hela laget behövs', 'Det är vår andra match för dagen. Byter vi ofta och peppar varandra från bänken orkar vi hålla tempot i alla fyra kvarterna.']],
    mote: 'Kungsbackas poäng är utspridda på flera spelare, så här gäller det att alla hittar sin spelare i försvaret. Nr 71 gjorde 17 och nr 75 gjorde 13 när laget vann mot Växjö. Möter vi dem högt upp på planen och hjälper varandra gör vi det svårt för dem att hitta samma rytm mot oss.'},
  {mot: 'marbo', id: '32777594', lag: 'region', d: '2027-03-13', t: '10:00', hall: 'Kinnahallen',
    punkter: [['Vi får mäta oss med serieledaren', 'Marbo har vunnit alla sina matcher i Region. Det är en rolig utmaning där vi kan spela modigt och se hur långt vårt spel räcker.'],
      ['En kvart i taget', 'Vi har visat att vi kan stå upp mot dem. Röd vann tredje kvarten med 8–7 den 7 november och var bara en poäng efter i första kvarten den 28 november. Nästa steg är att sätta ihop fler sådana kvartar i samma match.'],
      ['Tredje kvarten är en öppning', 'Det är där Marbo har haft minst marginal i Region, och Kvarnby vann den med 12–8. Kommer vi ut skärpta efter pausen finns det en chans för oss.'],
      ['Lugn med bollen', 'Marbo gör många poäng när de får springa. Tar vi hand om bollen, spelar till en fri kompis och tar oss hem snabbt får vi spela matchen i vårt tempo.']],
    mote: 'Marbo har fem spelare som gör tio poäng eller mer per match, så det är vårt lagförsvar som avgör. Nr 22 gjorde 30 poäng mot Växjö och nr 5 har gjort 22 och 16 i de två senaste. Kommer vi snabbt hem, stänger vägen till korgen och tar returen efter första skottet får de jobba för varje poäng.'},
  {mot: 'ytterby', id: '32777599', lag: 'region', d: '2027-03-13', t: '18:45', hall: 'Kinnahallen',
    punkter: [['Rycket runt paus', 'Andra kvarten är vår bästa i Region och i tredje brukar Ytterby tappa mest. Håller vi farten både före och efter pausen kan vi rycka där.'],
      ['Vi har en bra match att bygga på', 'Vit vann med 60–44 mot Ytterby i december och tog tredje kvarten med 22–12. Samma tålamod och samma fart efter paus vill vi se igen.'],
      ['Försvaret bär oss', 'Ytterby gör runt 35 poäng per match i Region. Fortsätter vi försvara som i höst ger vi oss själva ett bra läge att vinna.'],
      ['Ny match, ny energi', 'Vi har spelat redan på förmiddagen. Äter vi bra, vilar och laddar om tillsammans blir kvällsmatchen en chans att avsluta serien starkt.']],
    mote: 'Nr 22 är på väg uppåt med 12 och 19 poäng i de två senaste matcherna, och nr 21 har gjort poäng i alla fem. Hittar vi de två tidigt tar vi bort en stor del av deras spel. Ytterby har inte satt någon trepoängare i Region, så vi kan hålla ihop försvaret och skydda ytan närmast korgen.'},
];
const komKort = (d) => `${+d.slice(8)} ${['jan', 'feb', 'mar', 'apr', 'maj', 'jun', 'jul', 'aug', 'sep', 'okt', 'nov', 'dec'][d.slice(5, 7) - 1]}`;
const komTid = (m) => Date.parse(m.d + 'T' + m.t + '+01:00'), komKvar = () => KOMM.filter((m) => Date.now() < komTid(m) + 72e5).sort((a, b) => komTid(a) - komTid(b));
const komDag = (m, kort) => { const x = new Date(m.d + 'T12:00Z').toLocaleDateString('sv-SE', {weekday: 'long', day: 'numeric', month: 'long', timeZone: 'UTC'}); return kort ? komKort(m.d) : x[0].toUpperCase() + x.slice(1); };
const komSerie = (m) => m.lag === 'region' ? 'Region' : ALL[m.lag].serie;
const komHref = (m) => '#nasta-' + m.mot + (KOMM.find((x) => x.mot === m.mot) === m ? '' : '-' + m.id);
const komRad = (m) => `<a class="cupm" href="${komHref(m)}"><span class="t">${esc(komDag(m, 1))}</span><span>${esc(MOTST[m.mot].namn)}<small>${esc(komSerie(m))}, ${esc(m.hall)}</small></span><b>${esc(m.t)}</b><i>›</i></a>`;
function nastaRuta() {
  const el = $('#nastar'), m = komKvar()[0], vis = !!m && curView === 'sasong' && S === SEASONS[0]; el.hidden = !vis;
  if (vis) el.innerHTML = `<a href="${komHref(m)}"><span><small>Nästa seriematch, ${esc(komSerie(m))}</small>Vi mot ${esc(MOTST[m.mot].namn)}<small>${esc(komDag(m))}, ${esc(m.hall)}</small></span><b>${esc(m.t)}</b><i>›</i></a>`;
}
function komVisa() {
  const K = komKvar(); document.title = 'Kommande matcher, Högsbo Basket F13';
  $('#nm').innerHTML = `<p class="lead">Kommande matcher</p><p class="sub">${K.length ? 'Tryck på en match för att se genomgången.' : 'Inga fler matcher är inlagda just nu.'}</p>`
    + (K.length ? `<div class="card">${K.map(komRad).join('')}</div>` : '')
    + `<p class="note" style="margin-top:16px">Seriematcher som är inlagda i Profixio ${esc(KOMPER)}. Vårens matcher i DU14A och DU14B fanns inte med då.</p>`;
}
function nastaVisa(slug, id) {
  const G = KOMM.find((m) => m.mot === slug && (!id || m.id === id)) || (slug ? null : komKvar()[0]); if (!G) { komVisa(); return; }
  const N = MOTST[G.mot], X = ALL[G.lag], ms = [...X.matcher].sort((a, b) => (a.datum + a.tid).localeCompare(b.datum + b.tid)), n = ms.length, k = N.res.length;
  const su = (f) => ms.reduce((a, m) => a + m[f], 0), ns = (i) => N.res.reduce((a, r) => a + r[i], 0), r1 = (v) => (Math.round(v * 10) / 10).toFixed(1).replace('.', ','), v = ms.filter((m) => m.hogsbo > m.mot).length, nv = N.res.filter((r) => r[2] > r[3]).length;
  const pl = (l) => (X.tabell.find((r) => r.lag === l) || {plats: ''}).plats, d1 = (x) => (x < 0 ? '−' : '+') + r1(Math.abs(x)), kl = (x) => x < 0 ? 'neg' : 'pos';
  const rad = [['Vinster och förluster', `${v} och ${n - v}`, `${nv} och ${k - nv}`], ['Tabellplats', pl(X.team), pl(N.lag)], ['Poäng per match', r1(su('hogsbo') / n), r1(ns(2) / k)], ['Insläppta per match', r1(su('mot') / n), r1(ns(3) / k)],
    ['Senaste tre', ms.slice(-3).map((m) => m.hogsbo > m.mot ? 'V' : 'F').join(' '), N.res.slice(-3).map((r) => r[2] > r[3] ? 'V' : 'F').join(' ')]];
  const tot = N.sp.map((s) => s[2].reduce((a, b) => a + (b || 0), 0)), and = Math.round(100 * tot.reduce((a, b) => a + b, 0) / ns(2)), borta = N.sp.some((s) => s[2].includes(null));
  const mo = klMatcher().filter((m) => m.k === N.namn && m.s === SEASONS[0][0]), sen = komKvar().filter((m) => m !== G), spelad = Date.now() >= komTid(G) + 72e5;
  document.title = `Vi mot ${N.namn}, Högsbo Basket F13`;
  $('#nm').innerHTML = `<p class="nmb"><a href="#kommande">‹ Kommande matcher</a></p><p class="lead">Vi mot <b>${esc(N.namn)}</b></p><p class="sub">${esc(komDag(G))} kl. ${esc(G.t)}, ${esc(G.hall)}. ${esc(X.serie)}.${spelad ? ' Matchen är spelad.' : ''}</p>
  <div class="grid"><div class="card"><h2>Säsongen i ${esc(komSerie(G))}</h2><table><thead><tr><th class="l"></th><th>Vi</th><th>${esc(N.namn)}</th></tr></thead><tbody>${rad.map((r) => `<tr><td class="l">${r[0]}</td><td>${r[1]}</td><td>${r[2]}</td></tr>`).join('')}</tbody></table></div>
  <div class="card"><h2>Kvart för kvart</h2><p class="note">Poängskillnad per match i snitt.</p><table><thead><tr><th class="l">Kvart</th><th>Vi</th><th>${esc(N.namn)}</th></tr></thead><tbody>${[0, 1, 2, 3].map((i) => { const a = (su('h_q' + (i + 1)) - su('m_q' + (i + 1))) / n, b = N.res.reduce((s, r) => s + r[4][i][0] - r[4][i][1], 0) / k; return `<tr><td class="l">Q${i + 1}</td><td class="${kl(a)}">${d1(a)}</td><td class="${kl(b)}">${d1(b)}</td></tr>`; }).join('')}</tbody></table></div>
  <div class="card w"><h2 style="margin-bottom:8px">Vårt fokus</h2>${G.punkter.map(([a, b]) => `<p class="nmp"><b>${esc(a)}</b>${esc(b)}</p>`).join('')}</div>
  <div class="card w"><h2>Deras poänggörare</h2><p class="note">De här ${['', '', 'två', 'tre', 'fyra', 'fem', 'sex'][N.sp.length] || N.sp.length} står för ${and} % av lagets poäng. Senaste matchen står sist.${N.sp.filter((s) => s[1]).map((s) => ` Nr ${s[0]} hade ${esc(s[1])}.`).join('')}${borta ? ' Ett x betyder att spelaren inte var med.' : ''}</p><div class="scroll"><table><thead><tr><th class="l">Nr</th><th class="l">Match för match</th><th>Poäng</th><th>Snitt</th></tr></thead><tbody>${N.sp.map((s, i) => `<tr><td class="l"><b>${s[0]}</b></td><td class="l">${s[2].map((x) => x === null ? 'x' : x).join(', ')}</td><td>${tot[i]}</td><td>${r1(tot[i] / s[2].filter((x) => x !== null).length)}</td></tr>`).join('')}</tbody></table></div><p class="nmp" style="margin-top:12px"><b>Så möter vi dem</b>${esc(G.mote)}</p></div>
  ${mo.length ? `<div class="card"><h2>Våra möten i år</h2><p class="note">Alla våra lag den här säsongen. Vi först.</p>${mo.map((m) => `<a class="cupm" href="${m.url}"><span class="t">${esc(komKort(m.d))}</span><span>${esc(m.lag)}<small>${esc(m.var)}</small></span><b class="${kl(m.x)}">${m.h}–${m.o}</b><i>›</i></a>`).join('')}<p class="note" style="margin:12px 0 0"><a href="#klubb-${klSlug(N.namn)}" style="color:inherit">Alla möten med ${esc(N.namn)}</a></p></div>` : ''}
  <div class="card"><h2>${esc(N.namn)}s matcher</h2><p class="note">${esc(N.namn)} först.</p>${N.res.map((r) => `<div class="cupm"><span class="t">${r[0]}</span><span>${esc(r[1])}</span><b class="${kl(r[2] - r[3])}">${r[2]}–${r[3]}</b></div>`).join('')}</div>
  ${sen.length ? `<div class="card"><h2>Fler kommande matcher</h2>${sen.map(komRad).join('')}</div>` : ''}</div>
  <p class="note" style="margin-top:16px">Underlaget är litet, ${n} matcher för oss och ${k} för ${esc(N.namn)}. Källa: Profixio, hämtat ${esc(KOMPER)}.</p>`;
}
"""
i = p.index('// ---- Nästa match (patch_nasta)'); j = p.index('function route() {\n')
p = p[:i] + JS + p[j:]
R = [
 ('  <button id="t-sasong" role="tab"', '  <button id="t-nasta" role="tab" aria-selected="false" data-v="nasta" aria-label="Kommande matcher">Kommande<span class="km"> matcher</span></button>\n  <button id="t-sasong" role="tab"'),
 ("  $('#v-nasta').hidden = v !== 'nasta';", "  $('#v-nasta').hidden = v !== 'nasta'; $('#t-nasta').setAttribute('aria-selected', v === 'nasta');"),
 ("t0 === 'nasta' ? 'nasta' :", "t0 === 'nasta' || t0 === 'kommande' ? 'nasta' :"),
 ("if (curView === 'nasta') nastaVisa(); nastaRuta();", "if (curView === 'nasta') { if (t0 === 'kommande') komVisa(); else nastaVisa(...location.hash.slice(7).split('-')); window.scrollTo({top: 0}); } nastaRuta();"),
 ("location.hash = b.dataset.v === 'klubb' ? 'klubb' :", "location.hash = b.dataset.v === 'nasta' ? 'kommande' : b.dataset.v === 'klubb' ? 'klubb' :"),
 ('<style>#nm{max-width:960px}', '<style>#nm td.l{white-space:normal}.nmb{margin:0 0 6px}.nmb a{display:inline-flex;align-items:center;min-height:44px;color:var(--red);font-weight:700;text-decoration:none}@media(max-width:760px){.km{display:none}}@media(max-width:600px){nav.tabs [role=tablist] button{font-size:12px!important;padding:10px 0}}#nm{max-width:960px}'),
]
for a, b in R:
    assert p.count(a) == 1, (p.count(a), a[:90]); p = p.replace(a, b)
open(F, 'w', encoding='utf-8').write(p); print('ok')
