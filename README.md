# Högsbo Basket F13, statistik 2026-27

Statistiksida för Högsbo Basket F13 röd (DU14A Höst) och F13 vit (DU14B Höst) i Westra Baskets ungdomsserie för flickor U14.

Sidan visas på GitHub Pages: https://martinlandstrom.github.io/HogsbobasketF13/

- **Säsong:** poäng och fouls per kvart, poängsviter och deras betydelse, matcher, hemma och borta
- **Match:** resultat, coacher, poängförlopp med sviter och timeouts markerade, kvartar, poängtyper och laguppställningar
- **Spelare:** all spelarstatistik för röd, vit eller båda lagen, sorterbar, med varje spelares matcher
- **Tabell:** serietabellen
- **Analys:** har timeouts någon effekt på motståndarens poängsviter?

- **Lundaspelen:** egna sidor för Högsbolagen 2025, 2026 och 2027 med spelschema, resultat och grupptabeller

Data kommer från matchloggar och laguppställningar i Profixio. Högsbos spelare visas med förnamn och efternamnsinitial, motståndarnas spelare med tröjnummer.

Hela sidan är en fristående fil, `index.html`.

**Webbapp:** https://martinlandstrom.github.io/HogsbobasketF13/installera/ visar hur sidan läggs på hemskärmen (iPhone och Android). Ikon och namn styrs av `manifest.webmanifest`. Byggs index.html om: kör `python3 tools/patch_app.py index.html` sist, och `python3 tools/patch_logga.py index.html` för loggan i sidhuvudet (`logga.svg`).
