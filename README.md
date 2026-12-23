# Książki Marii Dunkel

Statyczny katalog na [biblioteka.mariadunkel.art](https://biblioteka.mariadunkel.art/).
Strona działa bez JavaScriptu. Linki do wydań prowadzą do zewnętrznych serwisów.

## Aktualizacja katalogu

Edytuj [books.json](books.json). Każda seria ma nazwę (`name`), datę premiery
pierwszego tomu (`startedOn`, format YYYY-MM-DD) i listę `books` w kolejności
czytania. Najnowsze serie trafiają na początek. Grupa „Poza serią” nie ma
daty i trafia na koniec.

Przykładowy wpis na liście `books`:

```json
{
  "title": "Tytuł książki",
  "links": {
    "ebook": "https://example.org/ebook",
    "print": "https://example.org/papier",
    "audiobook": "https://example.org/audio"
  }
}
```

Wstaw tylko adresy dostępnych wydań. Różne formaty mogą prowadzić do tego
samego miejsca. Jeśli książka nie ma jeszcze wydań, pomiń `links`.
Opcjonalne pole `goodreads` obok `title` zamienia tytuł w odnośnik do Goodreads.
Podawaj pełne adresy HTTP lub HTTPS.

## Budowanie i testy

Node.js 22 lub 24. Wykonaj `npm run build` i otwórz `dist/index.html`.
Każde uruchomienie zastępuje cały katalog `dist/`. Do generowania strony
wystarcza Node.js.

```sh
npm ci
npm test
npm run test:browser
```

Testy przeglądarkowe wymagają Chrome lub Chromium. Zmienna `CHROMIUM_PATH`
wskazuje plik wykonywalny (domyślnie `/usr/bin/chromium`). Playwright i axe
służą wyłącznie do testów. Testy sprawdzają adresy w HTML, bez wykonywania
zakupów ani połączeń ze sklepami.

GitHub Pages publikuje zawartość `dist/` po zmianach na gałęzi `develop`
przez workflow **Publish catalog** (`npm run build:catalog`).
Znak autorski pochodzi ze [strony Marii Dunkel](https://github.com/Cerralke/landing-page).
Kod jest dostępny na licencji MIT, a [Source Serif 4](static/fonts/SOURCES.md)
na odrębnej licencji OFL.
