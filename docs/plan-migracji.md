# Plan migracji — zaakceptowany i zrealizowany lokalnie

Data analizy i realizacji: 2026-12-04. Zakres: wyłącznie etap I. Użytkownik zaakceptował plan po aktualizacji dotyczącej ponownego użycia czytnika. Przebudowę wykonano lokalnie; nie wdrożono witryny i nie skonfigurowano usług.

Poniżej zachowano analizę i treść zaakceptowanego planu jako zapis decyzji. Opisy „przed migracją”, „proponowane” i ścieżki src/ odnoszą się do ówczesnego punktu wyjścia; dawne moduły są teraz w docs/archive/engine/src/. Aktualny stan i polecenia znajdują się w README, architektura.md oraz publikowanie.md.

## Podstawa analizy

Repozytorium `Cerralke/reader`, domyślna i jedyna dostępna gałąź `develop`, commit `f33e388726c3f33fe5a8b1dc5efc79389adc228d`. Brak AGENTS.md i innych instrukcji projektowych przed tą zmianą. Analiza objęła README, konfigurację npm/TypeScript, wszystkie moduły src/, testy, CI, przykład i wykaz fontów. Robocza gałąź dokumentacji: `docs/library-migration-plan`.

Pomocniczo przejrzano `Cerralke/landing-page` (main): README, index.html i assets/css/style.css. Jest to wzorzec spójności wizualnej, bez zmian w tamtym repozytorium. Stan rzeczywiście działającej strony i DNS nie został zweryfikowany; dokumentacja repo nie jest potwierdzeniem wdrożenia.

W reader są dwa przykładowe rozdziały Markdown i przykładowa okładka. Brak rzeczywistych książek autorki i śledzonych EPUB w aktualnym drzewie. Nie przeprowadzono audytu całej historii pod kątem wycieków. Nie znaleziono Naffy, konfiguracji produkcyjnego hostingu ani konwertera EPUB do HTML. `src/epub.ts` to eksport w przeciwnym kierunku: model Markdown → EPUB 3.

## Wykorzystanie istniejącego czytnika — aktualizacja planu

Na prośbę użytkownika ponownie oceniono src/reader.ts, src/html.ts, src/fonts.ts i scenariusze test/browser.mjs. **Docelowy czytnik będzie adaptacją istniejącego czytnika**, wykorzystywaną zarówno do lokalnego podglądu książki, jak i publicznego czytania. Nie tworzymy drugiego czytnika tylko do podglądu ani nowego projektu interfejsu od zera.

CSS w src/reader.ts i skrypt preferences są już zwykłym CSS/Vanilla JS umieszczonym w literałach TypeScript. Interfejs przeglądarkowy nie wymaga markdown-it, yaml ani fflate; zależności te należą do dotychczasowego silnika wydawniczego. Zatem ponowne użycie czytnika nie oznacza zachowania Node/npm w docelowym procesie.

| Obszar | Konkretne ponowne użycie i dostosowanie |
| --- | --- |
| src/reader.ts: css | Wydzielić istniejący CSS do web/assets/css/reader.css; zachować typografię, szerokość tekstu, responsywność, focus, skip link, cytaty i separatory. Usunąć tylko style wycofanych kontrolek i dopasować paletę. |
| src/reader.ts: preferences | Wydzielić i uprościć istniejący skrypt do web/assets/js/theme.js: jasny/ciemny, motyw systemowy i bezpieczna obsługa storage. Usunąć menu fontów, rozmiarów, szerokości, interlinii i sepię zgodnie z przyjętym uproszczeniem. Nie pisać alternatywnego mechanizmu motywu. |
| src/html.ts: page, article, toc, nawigacja | Zaadaptować istniejącą strukturę HTML do web/templates/reader.html; wstawić scalony tekst EPUB, spis kotwic, powrót do karty i zakup z metadanych. Zastąpić osobne strony rozdziałów sekcjami jednej strony; dostosować nagłówki, aby książka miała jeden główny h1. |
| src/fonts.ts i static/fonts/ | Zachować domyślną Literatę, jej lokalne pliki, kursywę, polskie glify i licencję. Zamienić interpolacje TypeScript na statyczny CSS, bez dynamicznego modułu fontów. Pozostałe fonty zachować jako materiały źródłowe. |
| src/progress.ts i integracja w html.ts | Nie przenosić zapisu/przywracania postępu, resume ani atrybutów danych używanych tylko przez tę funkcję. Skrypt publikowany nie może zawierać progress nawet jako nieaktywnego dodatku. |
| test/browser.mjs | Wykorzystać istniejące scenariusze responsywności, motywów, zablokowanego storage, klawiatury i braku JS jako podstawę kontroli zaadaptowanego czytnika; dostosować oczekiwania do kotwic i usuniętych funkcji. Nie utrzymywać npm tylko dla starych testów. |

**Ocena nakładu:** adaptacja jest korzystniejsza od nowego czytnika na podstawie przeglądu kodu, bez pomiaru czasu implementacji. Prace nad importem EPUB, JSON, katalogiem, kartami i integracją publikatora są wspólne dla obu wariantów. Wariant od zera dodatkowo wymagałby odtworzenia istniejących stylów, motywów i dostępności. Adaptacja wymaga głównie wydzielenia gotowych zasobów, usunięcia zbędnych funkcji i podmiany nawigacji; nie dodajemy warstwy zgodności ze starym generatorem, paczki npm ani równoległego procesu budowania. To wariant wybrany do realizacji.

Podgląd lokalny ma serwować dokładnie ten sam wygenerowany HTML/CSS/JS co publiczna wersja. Niepotwierdzone materiały można sprawdzać wyłącznie w prywatnym katalogu roboczym poza Git/public/ i przez lokalny serwer loopback; nie w publicznym preview Pages. Sam podgląd nie stanowi zgody na udostępnienie.

## Co zachować i co zmienić

| Element | Ocena i docelowa decyzja |
| --- | --- |
| example/ i okładka | Zachować bez usuwania; używać jako materiału testowego, nie publikować jako tytułu Marii Dunkel. |
| Semantyczny HTML, skip link, focus, responsywność w html.ts/reader.ts | Zaadaptować istniejący kod szablonu i CSS do wspólnego czytnika; nie odtwarzać od zera. |
| Spokojna typografia i lokalne fonty | Zachować domyślną Literatę i jej licencję; do public/ kopiować potrzebne pliki, bez menu pięciu krojów. |
| safeFile, walidacja URL, selektywne kopiowanie zasobów | Zachować zasady bezpieczeństwa w Pythonie, bez przenoszenia zależności Node. |
| Oddzielenie eksportu EPUB od dist i etapowe zastępowanie wyjścia | Zachować ideę izolacji i atomowego przygotowania, rozszerzyć na całą bibliotekę. |
| downloadUrl | Zastąpić listą kanałów zakupu z ceną, walutą, typem i kontrolą gotowości. Nie mapować automatycznie nieznanych starych linków na Stripe. |
| book.yaml, jedna książka na uruchomienie, osobne repo książki/pakiet npm | Zastąpić jednym katalogiem JSON dla wszystkich książek i wspólnym publikowaniem. |
| Markdown jako główne wejście, eksport EPUB | Wycofać z bieżącego procesu; zachować przykładowe źródła. Dodać nowy import gotowego EPUB. |
| src/progress.ts, resume, pozycja scroll, identyfikatory postępu | Usunąć z nowej witryny; nie zastępować innym śledzeniem. |
| Ustawienia fontów, szerokości, interlinii, sepia | Uprościć do motywu jasnego/ciemnego, preferencji systemowej i stałej wygodnej typografii. |
| Osobna strona dla każdego rozdziału | Zastąpić jednym pełnym HTML `/{slug}/czytaj/` z kotwicami i spisem treści. |
| package*.json, tsconfig, narzędzia Node, CI npm/EPUBCheck | Wycofać z aktywnego projektu po działającej migracji; historyczny silnik zachować w Git. Nowe testy: Python standard library. |
| Sitemap i description | Rozszerzyć o katalog, karty, canonical i OG, generowane lokalnie bez JS. |

## Struktura docelowa

```text
README.md, AGENTS.md, LICENSE
catalog/
  library.json                 jedyne edytowane metadane biblioteki i tytułów
content/
  {slug}/body.html              oczyszczona treść po zatwierdzonym imporcie
  {slug}/images/                wybrane ilustracje z EPUB
  {slug}/cover.jpg              okładka dopuszczona do publikacji
  legal/                       zatwierdzone treści informacyjne
web/
  templates/                   katalog, karta, reader.html z obecnego czytnika, informacje
  assets/css/reader.css        wydzielony i dostosowany CSS z src/reader.ts
  assets/css/site.css          wspólne style katalogu i kart
  assets/js/theme.js           uproszczony skrypt preferences z src/reader.ts
  assets/fonts/                wybrane fonty i wymagane licencje
public/                        jedyny katalog wdrażany, gotowe pliki w Git
  index.html
  {slug}/index.html
  {slug}/czytaj/index.html
  assets/                      tylko zasoby potrzebne stronie
  informacje/index.html
  regulamin/index.html         po zatwierdzeniu treści
  prywatnosc/index.html
  dostawa-i-reklamacje/index.html
  404.html, sitemap.xml, robots.txt
tools/
  publish.py                   import i publikowanie lokalne
  validate.py                  kontrola danych i public/
tests/                         unittest i małe sztuczne próbki EPUB
example/                       zachowane oryginalne materiały przykładowe
static/fonts/                  zachowany zbiór źródłowy fontów z licencjami
private/                       ignorowany pomocniczy katalog, nic w Git
  epub/                        preferowane EPUB całkiem poza repozytorium
  staging/                     niepubliczny wynik roboczy importu
  backups/                     lokalne kopie
  .env, orders/                nie używane w etapie I, zawsze ignorowane
docs/                          instrukcje techniczne, nigdy w public/
```

Wersjonowane content/ może zawierać tylko materiały dopuszczone do publicznego repozytorium. Niepotwierdzone teksty pozostają poza Git; samo wyłączenie czytnika nie chroni zawartości publicznego repo. Narzędzia nie kopiują katalogów rekurencyjnie bez listy dozwolonych plików. Prywatne dowody praw pozostają poza repo.

## Zgodność z Cloudflare Pages

Struktura `public/{slug}/index.html` i `public/{slug}/czytaj/index.html` odpowiada żądanym ścieżkom z ukośnikiem. Główny 404.html zapobiega traktowaniu brakujących adresów jak SPA. Projekt Pages: Git integration, preset None, root repo, output public, brak generowania na serwerze (pusta komenda; jeśli panel wymaga — `exit 0`). Brak wrangler, plików functions/ i bindings. Nie kopiujemy CNAME ani .nojekyll ze strony autorskiej.

Dokumentacja i limity sprawdzone w oficjalnych źródłach; szczegóły w [instrukcji Pages](cloudflare-pages.md). Jeden projekt i statyczne pliki mieszczą się w proponowanym modelu. Rzeczywista liczba plików i maksymalny rozmiar będą sprawdzane przed każdym wydaniem. Wyjście da się przenieść na inny hosting bez zmiany kodu.

## Kolejność realizacji po akceptacji

1. Zapisać punkt odniesienia Git i inwentaryzację materiałów; uzyskać potwierdzenia praw osobno dla każdego rzeczywistego tytułu. Uzgodnić gałąź produkcyjną: obecnie jest develop; zalecane docelowo main, bez automatycznej zmiany ustawień zdalnego repo.
2. Wprowadzić catalog/library.json i walidację, jawne flagi publikacji tekstu i gotowości sprzedaży. Przepisać przykład jako dane testowe, pozostawiając oryginał. Nie tworzyć fikcyjnej oferty autorki.
3. Najpierw wydzielić i zaadaptować obecny czytnik według mapowania powyżej: reader.css, theme.js, reader.html oraz lokalna Literata. Usunąć integrację postępu i zbędne ustawienia, zmienić nawigację na kotwice jednej strony. Użyć go do podglądu i publikacji. Przygotować wspólne szablony katalogu, karty, stron informacyjnych i public/; dopasować paletę strony autorskiej (#0b0b0d, #e5e0da), jasny motyw i kontrast bez projektowania czytnika od nowa.
4. Zaimplementować import EPUB w Pythonie: odczyt container/OPF/spine/nav, sanitacja, scalanie HTML i mapowanie kotwic/zasobów. Obsługiwać standardowe reflowable EPUB 2/3 bez DRM; nieobsługiwane cechy mają zatrzymywać import z raportem zamiast cicho gubić tekst.
5. Zaimplementować lokalne generowanie całej biblioteki do staging i bezpieczne zastępowanie public/. Nie czyścić źródeł. HTML katalogu, kart i SEO powstaje z jednego JSON; do hostingu trafia już gotowy wynik.
6. Dodać testy i kontrolę prywatności wyjścia, zaktualizować CI do weryfikacji bez generowania brakującej witryny. Usunąć aktywną zależność od npm i wycofane funkcje po potwierdzeniu działania zaadaptowanego czytnika. Wydzielony kod czytnika pozostaje aktywną częścią web/; pozostałe stare źródła silnika są dostępne w historii, teksty i okładki zachowane w drzewie.
7. Sprawdzić lokalnie katalog, cykle, dwie karty testowe, pełne rozdziały, linki, motywy, brak JS, klawiaturę, telefon i SEO. Uaktualnić instrukcje tak, aby odpowiadały rzeczywistym komendom; obecnie są projektem interfejsu.
8. Dostarczyć gotowe public/ i instrukcję konfiguracji. Tworzenie projektu Pages, preview w usłudze, DNS i produkcja dopiero na osobne polecenie. Etap I przygotowuje obsługę linków, ale nie uruchamia sprzedaży.

## Kryteria zakończenia etapu I

- Dodanie tytułu wymaga danych, pliku wejściowego i komendy lokalnej, bez pisania karty HTML; zmiana ceny/tytułu aktualizuje wszystkie wystąpienia i OG.
- Dwa tytuły testowe, cykl i książka samodzielna dowodzą obsługi wielu pozycji; przykłady nie udają oferty produkcyjnej.
- Brak potwierdzenia praw uniemożliwia publikację czytnika i treści w Git. Brak ceny/linku/gotowości ukrywa zakup; brak praw online nie wyklucza legalnej karty z zewnętrznymi ofertami.
- Podgląd i publiczny tekst korzystają z jednego zaadaptowanego czytnika opartego na istniejącym kodzie; brak drugiego interfejsu i zależności npm.
- Każda karta i tekst są dostępne bez JS. Spis treści prowadzi do poprawnych kotwic, zachowane kursywy, pogrubienia, sceny, ilustracje i kolejność rozdziałów.
- Nie ma kodu zapisu postępu, przywracania przewijania ani zakazanych funkcji. Motyw to jedyna zapisywana preferencja (opcjonalna; błędy storage nie blokują działania).
- public/ nie zawiera EPUB, źródeł, dokumentacji, kluczy ani danych klientów. Walidator odrzuca symlinki, wyjście poza katalog i przekroczenie limitów Pages.
- Zmiana hostingu polega na skopiowaniu public/. Podgląd lokalny nie wymaga npm ani budowania aplikacji.
- Instrukcje dodania, aktualizacji, importu, wdrożenia i powrotu do wcześniejszej wersji zostały wykonane na danych testowych.

## Decyzja do zatwierdzenia

Proponuję zatwierdzić powyższą strukturę, lokalny publikator Python bez zależności zewnętrznych, gotowe public/ w Git, adaptację obecnego czytnika do podglądu i publikacji oraz nowy importer EPUB. Akceptacja dotyczy przebudowy etapu I; nie obejmuje konfiguracji usług, DNS, produkcji ani płatności. Przed tym zatwierdzeniem zmieniona została wyłącznie dokumentacja i ochrona ignorowania plików.

## Archiwalna kontrola zmiany dokumentacyjnej przed implementacją

Sprawdzono git diff --check, lokalne odnośniki w README/AGENTS i pięciu dokumentach, pełne zachowanie starego README w oznaczonym archiwum oraz działanie .gitignore dla .epub/.EPUB/.ePuB, private/, .env i orders/. public/index.html nie jest ignorowany. Kod src/, testy, CI, konfiguracja npm, teksty i okładki nie zostały zmienione. Nie uruchamiano testów starej aplikacji: ta zmiana nie przebudowuje jej zachowania. Nie utworzono public/ ani nowych narzędzi; nie wykonano push ani zmian usług zewnętrznych.

## Wynik realizacji

Zrealizowano katalog wieloksiążkowy, wspólne karty i ich SEO/OG, adaptację czytnika, importer EPUB 2/3, lokalne generowanie, walidację, Python CI, pusty public/ bez fikcyjnej oferty oraz osobny lokalny przykład dwóch książek. „Pusty public/” oznacza witrynę bez tytułów, z działającą stroną główną, informacjami, CSS/fontami, sitemap i 404. Pliki źródłowe poprzedniego silnika przeniesiono bez kasowania do docs/archive/engine/; teksty, okładka i fonty zachowane.

Odstępstwa organizacyjne: archiwalny silnik zachowany również w drzewie zamiast wyłącznie w historii; testowe EPUB są składane w locie, więc nie ma ich nawet w fixtures Git. Dane autorki nie zostały wymyślone. Rzeczywista kontrola książki i praw pozostaje czynnością wydawniczą po dostarczeniu materiałów. Brancha domyślnego GitHub nie zmieniono; lokalna gałąź nadal docs/library-migration-plan. Szczegóły testów w weryfikacja.md.
