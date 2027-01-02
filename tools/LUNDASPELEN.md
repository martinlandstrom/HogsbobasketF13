# Uppdatera Lundaspelen 2027 på statistiksidan

Alla ändringar görs med `python3 tools/lundaspelen.py` (kör med `-h`). Skriptet kontrollerar siffrorna och vägrar spara om något inte går ihop. Ändra aldrig siffror för hand och gissa aldrig: det som inte går att läsa lämnas till nästa körning.

## Gör så här (från 1 jan 2027)

WebFetch mot cupen kräver Martins godkännande varje gång och ska inte användas. GitHub hämtar i stället, till grenen `synk`:

1. `git pull --rebase origin main`, sedan `gh workflow run lundaspelen.yml -R martinlandstrom/HogsbobasketF13 --ref main`, vänta tills körningen är klar (cirka en minut, `gh run list -w lundaspelen.yml -L 1`).
2. `python3 tools/lundaspelen.py synk` lägger in färdiga matcher med spelare och tabeller, och skriver ut slutspelsmatcher (färdigt kommando) och flyttade matcher. Är matchen inte klar: vänta 10 minuter och gör om från 1, högst tre gånger.
3. `status`, sedan steg 5 till 7 nedan (slutspel, slut, publicera).

Spelarna kommer från cupens livesida (`/parts/liveviewer_matchinfo/{id}`), eftersom målen är dolda i results_api för klassen 2027.

**Live:** arbetsflödet `lundaspelen-live.yml` följer dagens matcher var 10:e sekund till grenen `live` (en fil per läge: ställning och antal fouls, timeouts, start och stopp), och sidan läser därifrån. Kontrollera vid varje synk att det går: `gh run list -w lundaspelen-live.yml -L 1` ska vara in_progress under matchdagen, annars `gh workflow run lundaspelen-live.yml --ref main`. GitHubs egna scheman är ofta sena, lita inte på dem. En ändring i tools/live_matcher.js eller synk_matcher.js som pushas startar om det.

Resten av filen beskriver den gamla vägen med WebFetch.

## Gamla vägen

Sajten nås bara med WebFetch, inte med curl. Lägg alltid till ett nytt värde sist i adressen (klockslaget, t.ex. 1055) så att svaret är färskt.

| LAG | Lag | Lagsida (WebFetch) |
|---|---|---|
| 1 | Högsbo Basket 1, grupp 3 | https://lundaspelenbasketball.cupmanager.net/2027,sv,mobile/result/team/88053272?a=KLOCKSLAG |
| 2 | Högsbo Basket 2, grupp 5 | https://lundaspelenbasketball.cupmanager.net/2027,sv,mobile/result/team/88053276?a=KLOCKSLAG |
| 3 | Högsbo Basket 3, grupp 2 | https://lundaspelenbasketball.cupmanager.net/2027,sv,mobile/result/team/89853298?a=KLOCKSLAG |

Schemat (#lundaspelen-schema) visar också tre andra Högsbolag, bara med resultat och slutspel, inga spelare och ingen tabell. På sidan heter de F-14 Lag 1, F-14 Lag 2 och P-13 (cupens klasser GU13 och BU14):

| LAG | Lag | Lagsida (WebFetch) |
|---|---|---|
| 4 | GU13 lag 1, grupp 5 | https://lundaspelenbasketball.cupmanager.net/2027,sv,mobile/result/team/88053264?a=KLOCKSLAG |
| 5 | GU13 lag 2, grupp 3 | https://lundaspelenbasketball.cupmanager.net/2027,sv,mobile/result/team/88053268?a=KLOCKSLAG |
| 6 | BU14, grupp 7 (bytte från grupp 6 före 1 jan) | https://lundaspelenbasketball.cupmanager.net/2027,sv,mobile/result/team/88053260?a=KLOCKSLAG |

## Steg

0. Vid varje synk: är någon match för lag 4 till 6 spelad men EJ INLAGD (`status`), läs lagsidan och kör `match LAG ID --sida home|away --resultat hemma-borta` (eller `synk`, som även tar loggen). Slutspel och slut som i steg 5 och 6. Har en match flyttats i gruppspelet, ändra tid eller hall i CUP27/CUPX i index.html.

1. `python3 tools/lundaspelen.py status`. Leta upp matcher som har börjat men är EJ INLAGD eller SAKNAR SPELARE. Finns inga, och inget slutspel ska läggas in (steg 5), är körningen klar.
2. För varje sådan match, WebFetch (byt ID och KLOCKSLAG):
   `https://lundaspelenbasketball.cupmanager.net/rest/results_api/call?call=Match%28%7Bid%3AID%7D%29%7Baway%3A%7Bteam%3A%7B%7D%7D%2Chome%3A%7Bteam%3A%7B%7D%7D%2Cresult%3A%7B%7D%2Cfeed%3A%7Bevents%3A%5B%7B%7D%5D%7D%7D&lang=sv&nc=KLOCKSLAG`
   Fråga A: "Give the Match entity's finished, start; the home and away Team name.fullName; MatchResult homeGoals, awayGoals and periodScores."
   Är `finished` inte true: matchen pågår. Vänta 10 minuter (sleep) och läs igen, högst tre gånger, annars lämna den till nästa körning.
3. När matchen är klar, samma adress med nytt nc. Fråga B: "For every entity with __typename MatchGoal, MatchPlayerFoul or MatchTimeout, output one line: id;period;relativeTime;typename;side;value;homeScore;awayScore;playerNr;playerName;foulType. No other text."
   Spara raderna i en fil och kör `match LAG ID FIL --sida home|away --resultat hemma-borta` (sida = Högsbos sida, resultat i hemma-borta-ordning). Stoppar skriptet: hämta loggen igen med nytt nc, högst tre gånger. Går det ändå inte, kör utan FIL så att resultatet kommer ut, och låt spelarna vänta till nästa körning.
4. Läs lagsidan för de lag som spelat. Ta grupptabellen och kör `tabell LAG 'lag|vinster|förluster|gjorda|insläppta|poäng' ...` i tabellens ordning, med lagnamnen så som `status` visar dem.
5. Slutspel: läs lagsidorna. När Högsbolagets eget namn står i en slutspelsmatch (inte bara "2:an i Grupp 3") och den inte redan finns, kör `slutspel LAG 'datum|tid|hall|motståndare|B-slutspel, kvartsfinal|match-id'`. match-id är siffran i /result/live/ID. Är motståndaren inte klar, skriv till exempel "Vinnaren av match 04010801" och ändra senare med samma kommando. 1/8 = åttondelsfinal, 1/4 = kvartsfinal, 1/2 = semifinal. Lagsidan visar möjliga matcher för alla placeringar, så lägg bara in den som verkligen gäller laget. Har en match flyttats, rätta tiden med samma kommando.
6. Är laget utslaget eller har spelat final: `slut LAG 'Trea i gruppen, semifinal i B-slutspelet'` (hur långt laget kom, "vinst i B-slutspelet" om de vann finalen).
7. `python3 tools/lundaspelen.py kontroll`, sedan commit med kort svensk text och `git pull --rebase origin main && git push origin main`. Vid krock i index.html: släng den egna ändringen (`git rebase --abort`, `git reset --hard origin/main`) och gör om från steg 1.

Sidan ska aldrig länka till Lundaspelens sidor. Högsbos spelare visas med förnamn och initial, motståndare bara med tröjnummer.

## Slutspelets tider (lokal tid)

4 jan: 08:50, 09:30, 12:55, 13:40, 14:20, 17:45, 18:30, 19:10. 5 jan: semifinaler B 08:00, final A 08:20, final B 11:00, final C 11:05.
Provkörd 2026-12-24 17:50

Provkörd 24 dec 2026 från schemalagd synk.

## Sidan hämtar själv (25 dec 2026)

Tider, hallar, slutspelsmatcher och grupptabell hämtas av sidan direkt från cupen (lib/lundaspelen-tider.js, tools/patch_tider.py). GitHub synkar dessutom var 30:e minut kl. 08 till 20 den 2 till 5 januari till grenen `synk` (.github/workflows/lundaspelen.yml), som reserv. Grenen `synk` ska inte slås ihop med main. Stegen ovan gäller fortfarande för det som sparas i index.html. Är en match försenad och inte klar: lämna den till nästa körning.
