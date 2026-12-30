# Kommande matcher: så uppdateras fliken

Fliken (#kommande) och genomgångarna (#nasta-vastervik osv.) ligger i index.html i blocket `patch_kommande`. Ändra datan direkt i index.html. tools/patch_kommande.py är bara den första versionen och ska inte köras om.

- `KOMM`: våra kommande matcher (Profixio-id, vårt lag i ALL, datum, tid, hall) med texterna `punkter` (Vårt fokus) och `mote` (Så möter vi dem). En match försvinner ur listan av sig själv två timmar efter start. Möter vi samma lag två gånger får den andra matchen länken #nasta-<slug>-<id>.
- `MOTST`: motståndarens spelade matcher i samma serie, i tidsordning, med poäng per kvart, och deras främsta poänggörare.
- `KOMPER`: datum för senaste hämtningen.
- Räknas av sidan: våra siffror (ALL), tabellplats (ALL.<lag>.tabell), motståndarens snitt, form, kvartar och andel, våra möten i år.

## Efter en spelad match
1. Lägg in vår match i ALL enligt projektdokumenten (Region-serien, Uppdatering av statistiksidan, Alla lag per säsong, Fördjupad spelarstatistik). Uppdatera hela serietabellen.
2. Hämta nya spelade matcher för varje motståndare som är kvar i KOMM och lägg till i `res` och `sp`. Lag-id i Region (leagueid27888): Västervik 1591267, Kungsbacka 1597246, Marbo 1592138, Ytterby 1592747. Lista: /app/lx/competition/leagueid27888/teams/{id}?t=schedule&f=played
3. Kontrollera nummer mot laguppställningen (?tab=lineups). Samma spelare kan byta nummer mellan matcher, Marbos nr 22 hade nr 9 mot Växjö. null betyder att spelaren inte var med.
4. Kontroll som måste stämma: kvartarna summerar till slutresultatet, och `res` summerar till lagets matcher, vinster, gjorda och insläppta i serietabellen.
5. Skriv om `punkter` och `mote` för matcherna som är kvar, utifrån nya siffror och det vi lärde oss i matchen. Varje siffra i texten ska stämma med datan. Sätt `KOMPER`.
6. Nya matcher i Profixio (DU14A Vår 1188517, DU14B Vår 1188518, båda leagueid27875): lägg till i KOMM och MOTST. `komTid` räknar med +01:00, ändra till +02:00 för matcher från 28 mars 2027. Ta bort meningen om att vårens matcher saknas när de är inlagda.

## Språk
Skriv "vi", "vår" och "oss". Sportsligt, framåtblickande och om vår prestation, aldrig att vi är sämst eller svagast. Ingen form eller statistik för våra egna spelare. Motståndarens spelare bara med tröjnummer. Inga tankstreck som skiljetecken.
