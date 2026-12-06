# Instrukcje projektu — Biblioteka Marii Dunkel

Obowiązują nowe założenia użytkownika z 2026-12-04. Przeczytaj README i dokumenty w docs/. Archiwum opisuje wyłącznie stary kod.

## Aktualny zakres

Plan został zaakceptowany przez użytkownika i etap I zaimplementowano lokalnie. Utrzymuj istniejący publikator Python i gotowe public/. Nie dodawaj Node/npm ani alternatywnego czytnika. Polecenia: `python3 tools/publish.py generate`, `python3 tools/validate.py`, `python3 -m unittest discover -s tests -v`.

Czytnik w web/ jest adaptacją poprzedniego src/reader.ts i src/html.ts (obecnie zachowane w docs/archive/engine/src/). Zachowaj Literatę i licencje; brak progress/resume, pełny tekst z kotwicami. Archiwalny silnik i testy opisują dawny proces, nie wymagania nowej witryny. Przykładowa biblioteka: `example/library.json`, wynik wyłącznie `private/preview`; katalog produkcyjny nie zawiera jeszcze rzeczywistych tytułów autorki.

## Granice architektury

- Jeden katalog biblioteki, wspólne szablony i jedno logiczne źródło metadanych JSON. Adresy: `/{slug}/` i `/{slug}/czytaj/`.
- Statyczne HTML/CSS/Vanilla JS. Python lokalnie, preferowana biblioteka standardowa. Brak npm i kompilacji na hostingu w docelowym rozwiązaniu.
- Cloudflare Pages Free służy wyłącznie do hostowania public/. Nie dodawaj Workers, Functions, R2, D1, bazy, kont, backendu ani płatnych usług.
- Pełny tekst w jednej stronie HTML ze spisem treści, jasnym/ciemnym motywem i linkiem do karty. Nie zapisuj postępu, nie przywracaj pozycji, nie dodawaj zakładek, notatek, statystyk, DRM ani blokowania kopiowania.
- Każda karta ma HTML z własnym SEO i OG, dostępny bez JS. Przyciski zależą od dostępności w metadanych; nie twórz fikcyjnych linków ani cen.
- Preferuj prostotę; nie dodawaj funkcji na potrzeby hipotetycznej skali. Zachowuj dostępność, polskie znaki, formatowanie tekstu, oryginalne materiały i licencje zasobów.

## Publikacja i poufność

- Nie publikuj pełnej treści bez odrębnego potwierdzenia praw do udostępnienia. Istnienie pliku lub jego obecność w starym repo nie stanowi potwierdzenia.
- EPUB do sprzedaży, klucze API, dane klientów i rejestry zamówień nie mogą trafić do Git ani public/. Źródłowe EPUB trzymaj poza repo; private/ jest jedynie ignorowanym katalogiem pomocniczym.
- .gitignore nie chroni plików już śledzonych ani historii. Sprawdź indeks i wyjście publikatora; niczego nie usuwaj z historii bez osobnego uzgodnienia.
- Nie usuwaj istniejących tekstów, okładek i materiałów źródłowych. Etap migracji ma je zachować, nawet gdy nie są dopuszczone do publikacji.
- Sprzedaż: tylko zwykłe odnośniki do Stripe Payment Links lub innych kanałów. Żadnego osadzania płatności, formularza zamówienia czy danych kart w bibliotece. Stripe wymaga oceny każdego tytułu; nie zakładaj dopuszczalności erotyki.
- Automatyzacja Stripe/Apps Script/Sheets/Drive/Gmail to odrębny etap II; obecnie wyłącznie dokumentacja.
- Bez osobnego polecenia nie zmieniaj DNS, nie twórz rzeczywistych zasobów Cloudflare, nie wdrażaj produkcji ani nie konfiguruj rzeczywistych płatności. Przed konfiguracją ponownie sprawdź oficjalne limity i warunki usług.

## Weryfikacja po akceptacji

Testuj import EPUB (kolejność spine, linki, formatowanie, odrzucanie niebezpiecznych archiwów/HTML), warunki publikacji i sprzedaży, spójność generowanych metadanych i brak prywatnych plików. Sprawdź na telefonie, z klawiaturą i bez JS. Nie dodawaj zależności testowych npm; proste testy Pythona i kontrola w dostępnej przeglądarce wystarczą. Zmiany dokumentacji sprawdzaj pod kątem linków i zgodności z rzeczywistym statusem implementacji.
