# Architektura biblioteki

Status: zaimplementowano lokalnie po akceptacji planu. Konfiguracja usług zewnętrznych i publikacja produkcyjna pozostają osobnym krokiem.

## Przepływ danych

Prywatny EPUB → lokalny import do private/staging → kontrola redakcyjna i praw → zatwierdzone content/ → lokalne generowanie z catalog/library.json i web/ → public/ w Git → Cloudflare Pages.

Metadane edytuje się wyłącznie w catalog/library.json. Kopie w wygenerowanych HTML nie są drugim źródłem danych i nie należy edytować ich ręcznie. Katalog, karty, czytniki, sitemap oraz SEO korzystają z tych samych rekordów. Wszystkie publiczne informacje, w tym ceny i linki, są jawne; JSON nie zawiera sekretów ani prywatnych ścieżek do EPUB lub identyfikatorów plików Drive.

## Model JSON

Poniższy rekord jest przykładem schematu, nie ofertą ani potwierdzeniem praw:

```json
{
  "site": {
    "title": "Biblioteka Marii Dunkel",
    "origin": "https://biblioteka.mariadunkel.art",
    "author": "Maria Dunkel",
    "salesReady": false
  },
  "series": [
    {"id": "cykl-przykladowy", "name": "Przykładowy cykl"}
  ],
  "books": [{
    "slug": "tytul-przykladowy",
    "published": false,
    "title": "Tytuł przykładowy",
    "language": "pl",
    "seriesId": "cykl-przykladowy",
    "volume": 1,
    "cover": "content/tytul-przykladowy/cover.jpg",
    "blurb": "Opis książki.",
    "publication": {"publisher": "Do uzupełnienia", "year": null, "isbn": null},
    "online": {
      "enabled": false,
      "rightsConfirmed": false,
      "confirmedOn": null,
      "body": null
    },
    "seo": {"description": "Krótki opis do wyszukiwarek."},
    "sales": []
  }]
}
```

Kanał zakupowy ma np. `kind: "epub"`, `provider: "stripe"`, `label: "Kup EPUB"`, `url`, `priceMinor: 1990`, `currency: "PLN"`, `enabled`, `complianceConfirmed`. To opis pól; nie wpisujemy testowego linku do oferty publicznej. Kanały zewnętrzne mogą mieć kind paper/ebook i własną etykietę, np. „Wydanie papierowe — Empik”, bez ceny, jeśli jej nie znamy. Lista pozwala przypisać różne kanały tytułom bez zmian kodu.

Walidacja: unikalny stały slug ASCII, brak kolizji z assets/informacje/regulamin/prywatnosc/dostawa-i-reklamacje, znany seriesId, numer tomu dodatni, sensowne typy i wymagane opisy/okładki, HTTPS bez credentials dla ofert, poprawna waluta i całkowita dodatnia cena dla płatnego EPUB. Cena formatowana lokalnie z jednostek najmniejszych; musi być ręcznie porównana z ofertą operatora, bo witryna nie odpytuje Stripe.

## Warunki widoczności

- Katalog: tylko published=true; książki grupowane po seriesId, tomy w kolejności volume; pozycje samodzielne mają seriesId i volume równe null. Nazwa cyklu pochodzi z jednej tabeli series.
- Karta: okładka, tytuł, blurb, cykl/tom, dostępne dane wydawnicze; puste ISBN i inne pola nie tworzą pustych etykiet.
- Czytnik i przycisk „Czytaj za darmo online”: online.enabled oraz rightsConfirmed i istniejące zatwierdzone body. Brak któregokolwiek warunku przy żądaniu publikacji czytnika ma zatrzymać generowanie, a nie opublikować niepełny tekst.
- „Kup EPUB — cena”: kompletne dane aktywnego kanału EPUB, site.salesReady=true i complianceConfirmed=true. Dla Stripe URL Payment Link, bez SDK i osadzania formularza. Zablokowany tytuł nie może skorzystać ze Stripe przez samą zmianę etykiety operatora.
- Inne dostępne kanały mają własne flagi; również nie uruchamiamy aktywnej sprzedaży przed ustaleniem treści prawnych. Można opublikować katalog bez sprzedaży albo później tylko z ofertami zewnętrznymi.

Potwierdzenie praw do pełnego tekstu i dopuszczalność sprzedaży to dwie niezależne decyzje. W publicznym repo także body.html jest publiczne. Nie zatwierdzać go przed potwierdzeniem publikacji; dowody zgód przechowywać prywatnie.

## Ponowne użycie czytnika

Warstwa czytania powstała przez adaptację src/reader.ts i src/html.ts, zgodnie z mapowaniem w [planie migracji](plan-migracji.md). Gotowy CSS trafia do web/assets/css/reader.css, uproszczony skrypt preferences do web/assets/js/theme.js, a istniejąca struktura strony do web/templates/reader.html. Interpolacje TypeScript zastępujemy statycznymi zasobami lub danymi szablonu; nie kompilujemy czytnika i nie przenosimy zależności npm.

Zachowujemy domyślny lokalny krój Literata, polskie glify i kursywę z istniejących zasobów. Usuwamy progress/resume, upraszczamy ustawienia do motywu i zastępujemy nawigację stron rozdziałów kotwicami pełnego tekstu. Katalog i karta to nowe widoki; importer EPUB i publikator Python przygotowują treść dla tego samego czytnika, bez przepisywania jego warstwy przeglądarkowej od zera.

Lokalny podgląd i publikacja używają tego samego szablonu oraz zasobów. Nie powstaje osobna aplikacja podglądu ani adapter wymagający uruchamiania starego silnika. Tożsamość czytnika nie zmienia zasad prywatności materiałów roboczych ani potwierdzania praw.

## HTML i interfejs

HTML istnieje na dysku dla każdego adresu; katalog i treści nie są pobierane dopiero przez JS. Wspólne szablony generują tytuł, meta description, canonical, og:title, og:description, og:type, og:url, og:image i alt okładki. Canonical kart wskazuje domenę biblioteki i stały slug; obraz OG ma absolutny URL. Czytnik ma własny tytuł i canonical do /czytaj/, nie do karty. Sitemap zawiera tylko opublikowane adresy, bez private i niedostępnych czytników.

Karta oraz katalog: minimalistyczna paleta strony autorskiej i wyeksponowane okładki. Czytnik: około 65ch szerokości, wygodna interlinia i skalowana typografia, zachowane semantyczne formatowanie oraz naturalne przewijanie. Jedna pełna strona tekstu, spis treści z kotwicami, link do karty i aktywnego EPUB. Brak paginacji i śledzenia.

CSS respektuje motyw systemowy; prosty przycisk JS przełącza jasny/ciemny. Opcjonalny zapis wyłącznie motywu przez guarded localStorage, bez danych o tekście lub pozycji. Czytanie i nawigacja działają przy wyłączonym JS i storage. Bez animacji, analityki i zewnętrznych fontów. Wykorzystujemy dotychczasową lokalną Literatę wraz z licencją i systemowym stosem szeryfowym jako fallback.

## Izolacja i przenośność

Publikator składa pełną nową witrynę do lokalnego staging, waliduje, następnie zastępuje wyłącznie wygenerowane public/. Błąd nie niszczy poprzedniej wersji. Nie podąża za symlinkami i nie publikuje zawartości repo automatycznie. Spis zasobów jest jawny; kontrola rozszerzeń jest dodatkowym zabezpieczeniem, nie jedynym.

Dostarczamy zwykłe pliki; Cloudflare nie jest częścią logiki. Bez funkcji serwerowych i konfiguracji wymagającej Wrangler. Wszystkie odwołania wewnętrzne korzystają z docelowych ścieżek od korzenia biblioteki. Specyficzne przekierowania ewentualnych starych URL dopiero po inwentaryzacji rzeczywistych adresów; nie zakładamy, że stary przykład był produkcją.

## Struktura robocza

- catalog/library.json — jedyne metadane produkcyjne; obecnie bez tytułów.
- content/ — wyłącznie zatwierdzone do ujawnienia treści i ilustracje; content/legal/informacje.html jest stroną informacyjną przed uruchomieniem sprzedaży.
- web/templates/ — page.html, catalog.html, card.html i zaadaptowany reader.html.
- web/assets/ — reader.css ze starego czytnika, site.css, theme.js i Literata z licencją.
- tools/ — publish.py (CLI i generator), epub.py (import), common.py (walidacja fragmentów/ścieżek), validate.py (kontrola i porównanie wyniku).
- public/ — gotowa, wersjonowana witryna, jedyny katalog dla Pages.
- example/library.json i example/library/body.html — jawne przykłady MIT, generowane wyłącznie na żądanie do private/preview. Stare example/chapters i okładka zachowane.
- tests/ — testy standardowej biblioteki i opcjonalny test dostępnej przeglądarki; EPUB powstają tylko tymczasowo podczas testów.
- private/ — ignorowane staging, podglądy i lokalne kopie; nie udostępniać przez hosting. EPUB sprzedażowe preferowane całkiem poza repo.
- docs/archive/engine/ — zachowany stary kod, testy i konfiguracja npm, nieaktywne w nowym procesie. static/fonts/ zachowuje pełny oryginalny zbiór zasobów.

Dodatkowa lista legal w JSON zawiera rekordy `{slug, title, body, approved}`. Dozwolone slug: regulamin, prywatnosc, dostawa-i-reklamacje. Dopiero approved=true publikuje stronę i link w stopce. salesReady=true wymaga wszystkich trzech zatwierdzonych stron; sama obecność pliku nie oznacza zatwierdzenia treści prawnej. Nie ma jeszcze aktywnych takich rekordów.

Metadane obrazów OG pochodzą z okładki. Strona informacyjna i pusty katalog nie wymyślają grafiki OG. Podglądy generowane do private/ mają noindex,nofollow; to wskazówka dla robotów, nie kontrola dostępu.
