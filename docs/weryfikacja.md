# Weryfikacja etapu I

Data: 2026-12-04. Praca lokalna w gałęzi docs/library-migration-plan, punkt wyjścia starego silnika f33e388726c3f33fe5a8b1dc5efc79389adc228d. Nie wykonywano push, konfiguracji Cloudflare/DNS, wdrożenia produkcji ani konfiguracji płatności.

## Wyniki

- `python3 -m unittest discover -s tests -v`: **12 testów, OK**. Obejmują kolejność spine EPUB 2/3, NCX/nav, kursywę i pogrubienia semantyczne oraz CSS, separatory, obrazy, przypisy, przebieg import → publikacja → wycofanie, odrzucanie niebezpiecznych ZIP/HTML/CSS, prawa do tekstu, warunki kanałów sprzedaży, metadane, powtarzalność wyniku, brakujące kotwice i zachowanie poprzedniej witryny po błędzie.
- `python3 tools/validate.py`: **OK, 14 plików** gotowej witryny produkcyjnej bez tytułów. Kontrola zgodności z aktualnymi źródłami nie wymaga zmiany plików w public/.
- `python3 tools/validate.py --catalog example/library.json --output private/preview`: **OK, 20 plików**, dwie przykładowe karty i czytniki; cykl oraz książka samodzielna. Przykłady nie są ofertą Marii Dunkel.
- Headless Chromium: **OK**, szerokości 320, 768 i 1280 px. Przejście katalog → karta → czytnik, kotwice, brak poziomego przewijania, klawiatura i skip link, preferencja motywu po odświeżeniu, lokalne fonty z polskimi znakami i kursywą, powiększenie bazowego tekstu do 200%, czytanie i nawigacja bez JS, przełączanie motywu przy zablokowanym localStorage. W pamięci witryny pojawia się wyłącznie library-theme.
- Obejrzano zrzuty katalogu na komputerze i czytnika na telefonie. Sprawdzono kontrast i czytelność wizualnie; nie jest to audyt ani certyfikat WCAG.
- `git diff --check`: OK. Oryginalny kod silnika zachowany bajtowo w docs/archive/engine/, oryginalne teksty i okładka w example/ oraz zbiór fontów w static/fonts/ pozostały zachowane. Publiczny wynik nie zawiera narzędzi, dokumentacji, metadanych źródłowych ani EPUB.

## Powtórzenie testu przeglądarkowego

Opcjonalnie, jeśli Python Playwright i Chromium są już dostępne w środowisku testowym:

```sh
python3 tools/publish.py generate --catalog example/library.json --output private/preview
python3 tests/check_browser.py
```

Ten test używa lokalnego serwera loopback na wolnym porcie i headless Chromium z /usr/bin/chromium. Nie jest wymaganiem publikowania ani CI i nie wprowadza npm. Nie instaluje przeglądarki ani bibliotek. Zrzuty zapisuje wyłącznie w ignorowanym private/verification/. Podstawowe testy i generator działają bez Playwright.

## Granice weryfikacji i uruchomienia

Nie dostarczono rzeczywistych EPUB autorki ani potwierdzeń praw; nie wykonano redakcyjnej kontroli konkretnej książki. Importer ma celowo ograniczony zakres opisany w publikowanie.md i przerywa przy nieobsługiwanych cechach. Testy wykorzystują syntetyczne EPUB tworzone w katalogach tymczasowych; pliki sprzedażowe nie trafiły do Git.

Nie zweryfikowano działania integracji Pages, certyfikatu własnej domeny, aktualnego stanu DNS ani rzeczywistych ofert operatorów. Dokumentacja wskazuje oficjalne źródła sprawdzone przy planowaniu. Te działania wymagają osobnego polecenia. Przed publicznym uruchomieniem trzeba uzupełnić właściwe treści i informację o prywatności; przed sprzedażą zatwierdzić dokumenty prawne, dopuszczalność każdego tytułu i ukończyć odrębny etap II.

Nie implementowano automatyzacji Apps Script. Plan obsługuje ryzyko niepewnego wyniku e-maila, ale nie jest obietnicą wysyłki exactly-once. Statyczna biblioteka działa niezależnie od przyszłego systemu realizacji.
