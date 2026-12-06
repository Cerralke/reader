# Publikowanie i aktualizacja książek

Python 3.11+; bez instalowania pakietów, npm i kompilacji. Polecenia wykonuj z korzenia repozytorium. Gotowe pliki wersjonujemy w public/ i udostępniamy bez budowania na hostingu.

## Lokalny podgląd

```sh
python3 -m http.server 3000 --bind 127.0.0.1 --directory public
```

Otwórz http://localhost:3000/. Zakończenie: Ctrl+C. Nigdy nie serwuj całego repozytorium, private/ jako całości ani katalogu z EPUB. Lokalny serwer nie odwzorowuje przekierowań Pages; do publicznego działania wymagany jest właściwy hosting.

Podgląd z dwoma przykładami (bez zmiany katalogu produkcyjnego):

```sh
python3 tools/publish.py generate --catalog example/library.json --output private/preview
python3 tools/validate.py --catalog example/library.json --output private/preview
python3 -m http.server 3000 --bind 127.0.0.1 --directory private/preview
```

Czytnik jest identyczny w podglądzie i publikacji: wspólny szablon i adaptowane zasoby poprzedniego czytnika. Nie ma osobnej aplikacji ani starego generatora Node. Wynik private/ zawiera noindex, ale nie jest przez to chroniony przed dostępem. Nie wysyłaj go do Pages. Niepotwierdzone materiały pozostają w prywatnym staging i poza Git; generator biblioteki wymaga potwierdzonych praw także dla roboczego katalogu zawierającego tekst.

## Dodanie książki

1. Potwierdź możliwość ujawnienia metadanych i okładki, a osobno pełnego tekstu. EPUB źródłowy przechowuj poza repo. Jeśli nie ma zgody na pełny tekst, można przygotować kartę bez czytnika i bez body.html w publicznym Git.
2. Dodaj rekord do books w catalog/library.json według [modelu danych](architektura.md). Wybierz stały slug ASCII, np. tytul-ksiazki. Uzupełnij tytuł, język, blurb, opis SEO, okładkę i informacje wydawnicze. Przykład schematu w dokumentacji ma published=false, online.enabled=false i rightsConfirmed=false — nie zmieniaj potwierdzenia praw bez decyzji wydawcy. seriesId i volume są null dla książki samodzielnej; cykl dodaje się raz do series.
3. Wgraj zatwierdzoną okładkę do content/{slug}/cover.jpg (lub PNG/WebP). W JSON wpisz jej ścieżkę od korzenia repo. Nie kopiuj katalogu EPUB do content/.
4. Gdy pełny tekst jest przeznaczony do udostępnienia, zaimportuj gotowy EPUB:

   ```sh
   python3 tools/publish.py import-epub --input /prywatny/katalog/ksiazka.epub --slug moj-tytul
   ```

   Wynik powstaje w **private/staging/moj-tytul/**: body.html, images/ jeśli potrzebne i report.json. Import nie zmienia katalogu ani zgód. Nie nadpisuje istniejącego staging — przed kolejnym importem zachowaj poprzedni katalog pod inną nazwą. Raport zawiera kolejność spine, nazwy rozdziałów, ostrzeżenia, liczbę obrazów i metadane EPUB.
5. Porównaj cały wynik z EPUB, sprawdź raport i prawa do udostępnienia. Dopiero po zatwierdzeniu skopiuj **body.html i images/** do content/moj-tytul/. report.json i EPUB pozostają prywatne. Ustaw online.body na content/moj-tytul/body.html, rightsConfirmed=true, confirmedOn w formacie YYYY-MM-DD i enabled=true. Bez tych pól generator nie publikuje tekstu. Treść z body w publicznym repo także wymaga zgody, niezależnie od enabled/published.
6. Ustaw published=true dla gotowej karty. Pozostaw sales=[] i site.salesReady=false w etapie I. Nie publikuj testowych adresów zakupu. Po osobnym uruchomieniu etapu II kanały mają własne flagi, operatora, URL i ceny; tytuły niedopuszczone przez Stripe korzystają z innego legalnego kanału albo są bez sprzedaży.
7. Wygeneruj i sprawdź:

   ```sh
   python3 tools/publish.py generate
   python3 tools/validate.py
   python3 -m unittest discover -s tests -v
   ```

8. Obejrzyj katalog, kartę, czytnik, polskie znaki, kolejność i spis rozdziałów, obrazy, kursywę, pogrubienia, sceny i przypisy. Sprawdź telefon, zoom 200%, klawiaturę, motywy i działanie bez JS. Sprawdź źródło HTML: title, description, canonical, OG i absolutny URL okładki. Testy automatyczne nie zastępują kontroli wydawniczej konkretnego EPUB.
9. Sprawdź git diff, pliki śledzone i public/. Dodawaj konkretne zatwierdzone ścieżki, bez git add -f. Metadane, zatwierdzone content/ i gotowe public/ powinny trafić do jednego commitu. Po konfiguracji Pages procedura wydania to gałąź → PR i publiczny preview → kontrola → główna gałąź. Sama akceptacja planu nie upoważnia do konfiguracji usług ani wdrożenia produkcji.

## Aktualizacja i wycofanie

Tytuł, opis, cykl, cenę lub kanał zmieniaj wyłącznie w JSON, następnie generuj całość i sprawdź katalog, kartę, czytnik i SEO. Nie edytuj public/ ręcznie. Zmiana tekstu wymaga ponownego importu do nowego staging i porównania wersji. Slug zachowaj; zmiana sluga zmienia adresy i wymaga osobnego planu przekierowań.

Wyłączenie online.enabled usuwa czytnik i używane wyłącznie przez niego obrazy przy następnym pełnym generowaniu. Wyłączenie published usuwa kartę, wpis katalogu i sitemap. Poprzedni wynik public/ jest zastępowany dopiero po walidacji nowego; błąd danych lub linków pozostawia starą witrynę. Nie uruchamiaj dwóch publikatorów dla tego samego katalogu jednocześnie. Jeśli po przerwaniu procesu pozostało public.previous, zachowaj kopię i przywróć poprzednią witrynę po sprawdzeniu jej zawartości — narzędzie nie usuwa tej kopii automatycznie przy kolejnym uruchomieniu.

Usunięcie pliku z bieżącej wersji nie usuwa go z publicznej historii Git ani dawnych preview. Procedura wycofania wdrożenia jest w [instrukcji Pages](cloudflare-pages.md). Plik dostarczany nabywcom w przyszłym etapie II aktualizuje się osobno w prywatnym Drive.

## Zakres importera EPUB

Importer w tools/epub.py obsługuje nieszyfrowane, reflowable EPUB 2/3 z XHTML UTF-8. Czyta container.xml, OPF, manifest i **wszystkie dokumenty spine w zadanej kolejności**, także pozycje nieliniowe, aby nie pominąć tekstu. Nav EPUB 3 i NCX EPUB 2 są odczytywane do raportu nazw rozdziałów. Spis treści czytnika wynika z nagłówków scalonych sekcji; bez nagłówka użyta zostaje nazwa z nawigacji EPUB. Wewnętrzne kotwice i linki między dokumentami są przepisywane na unikalne ID.

Zachowuje semantyczne kursywy, pogrubienia, nagłówki, listy, cytaty, separatory hr, obrazy PNG/JPEG/GIF/WebP, lokalne przypisy i odnośniki. Obrazy wymagają alt. Prosty CSS font-style:italic, font-weight:bold/700 i text-align:center jest przekładany na bezpieczne elementy/klasy; klasy scene, scene-break i separator oznaczają separator scen. Wybrane właściwości układu są pomijane z ostrzeżeniem, ponieważ wygląd kontroluje czytnik.

Nieznana klasa, złożony selektor/deklaracja CSS, multimedia, SVG/MathML, aktywny HTML, brak kotwicy, link do tekstu poza spine lub fixed layout przerywają import. Podobnie szyfrowanie (także obfuskacja fontów), DTD/encje, inne kodowania niż UTF-8, traversal, duplikaty ścieżek, symlinki i nadmierna kompresja. Komunikat błędu wymaga opracowania źródłowego EPUB lub kontroli redakcyjnej; nie omijaj błędu przez kasowanie fragmentów tekstu. Nie gwarantujemy konwersji dowolnego EPUB bez dostosowania. Nie importujemy zdalnych zasobów ani oryginalnego CSS do witryny.

Limity importu: 5000 wpisów ZIP, 100 MiB łącznie po rozpakowaniu, 25 MiB na plik i współczynnik kompresji do 200. Archiwum jest najpierw sprawdzane i przetwarzane w pamięci, a dopiero kompletny poprawny wynik zapisywany. Import nigdy nie zapisuje oryginalnego EPUB do wyniku.

## Kontrola wyjścia i prywatności

validate.py sprawdza katalog, flagi praw i sprzedaży, pojedynczy h1, unikalne ID, lokalne linki i kotwice, symlinki, listę rozszerzeń publicznych, rozmiary/ilość plików Pages, znane wzorce kluczy Stripe i kluczy prywatnych oraz brak kodu postępu. Porównuje też zawartość plików z ponownym generowaniem w prywatnym katalogu tymczasowym; nie poprawia niejawnie public/. Opcja --no-freshness wyłącza tylko to porównanie do diagnostyki.

.gitignore blokuje EPUB niezależnie od wielkości liter, private/, lokalne sekrety i rejestry. Walidator sprawdza również indeks Git pod kątem EPUB, private/, orders/, order-logs/ i .env. Nie jest pełnym skanerem wszystkich danych klientów ani dowolnego sekretu. Nie zmieniaj nazw prywatnych plików, by ominąć reguły. Publikator kopiuje tylko konkretne zatwierdzone treści i zasoby; dokumentacja, narzędzia i źródłowy katalog danych nie są kopiowane.
