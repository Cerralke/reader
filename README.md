# Biblioteka Marii Dunkel

Statyczny katalog książek, karty tytułów i bezpłatny czytnik pełnego tekstu. Docelowy adres: **biblioteka.mariadunkel.art**. HTML, CSS i Vanilla JavaScript; lokalne narzędzia wydawnicze wymagają wyłącznie Pythona 3.11+ i biblioteki standardowej. Bez npm, frameworków, backendu i budowania na hostingu.

## Uruchomienie

Gotowa witryna jest w `public/`; tylko ten katalog należy udostępniać:

```sh
python3 -m http.server 3000 --bind 127.0.0.1 --directory public
```

Otwórz http://localhost:3000/. Zakończenie: Ctrl+C. Katalog produkcyjny jest celowo pusty: nie dostarczono jeszcze książek Marii Dunkel z potwierdzeniem praw do pełnego tekstu. Żadne przykłady nie są przedstawiane jako jej oferta.

## Przykładowa biblioteka i kontrola

```sh
python3 tools/publish.py generate --catalog example/library.json --output private/preview
python3 tools/validate.py --catalog example/library.json --output private/preview
python3 -m http.server 3000 --bind 127.0.0.1 --directory private/preview
```

Pod tym samym lokalnym adresem dostępne będą dwie pozycje demonstracyjne: cykl i książka samodzielna. Są opisane jako przykłady na licencji MIT. Czytnik jest adaptacją poprzedniego czytnika: zachowuje jego CSS, semantyczny HTML, lokalną Literatę i obsługę motywu. Pełny tekst ma jedną stronę z kotwicami; nie zapisuje postępu. Lokalny podgląd i publiczna wersja używają tych samych szablonów i zasobów.

Po edycji danych, treści lub szablonów:

```sh
python3 tools/publish.py generate
python3 tools/validate.py
python3 -m unittest discover -s tests -v
```

`validate.py` sprawdza także, czy zapisane `public/` odpowiada źródłom. Hosting niczego nie generuje. CI używa Pythona; nie instaluje npm. Opcjonalny test Chromium opisano w [wynikach kontroli](docs/weryfikacja.md).

## Dokumentacja

- [Publikowanie, aktualizacja i import EPUB](docs/publikowanie.md)
- [Architektura, struktura i metadane](docs/architektura.md)
- [Cloudflare Pages, domena, wdrożenia i powrót do wcześniejszej wersji](docs/cloudflare-pages.md)
- [Weryfikacja i ograniczenia](docs/weryfikacja.md)
- [Plan późniejszego etapu sprzedaży](docs/sprzedaz-etap-ii.md)
- [Zaakceptowany plan migracji i historia decyzji](docs/plan-migracji.md)
- [Instrukcje agentów](AGENTS.md)

Etap I został zaimplementowany lokalnie. Cloudflare, DNS, rzeczywiste płatności i automatyzacja dostaw nie zostały skonfigurowane. Przed publicznym uruchomieniem potrzebne są właściwe materiały i kompletna informacja o prywatności; przed sprzedażą również zatwierdzone warunki prawne i etap II. Importer ma celowo ograniczony zakres obsługi EPUB — sprawdź raport i porównaj tekst przed publikacją.

Oryginalny silnik TypeScript zachowano w `docs/archive/engine/`, a [jego instrukcję](docs/archive/reader-engine.md) oznaczono jako archiwalną. Nie jest częścią bieżącego procesu. Oryginalne przykładowe teksty, okładka i fonty pozostały zachowane. Kod ma licencję MIT; fonty mają odrębne licencje. Licencja narzędzi nie udziela praw do książek autorki. Sprzedażowe EPUB zawsze poza publicznym Git i `public/`.
