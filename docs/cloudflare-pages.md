# Cloudflare Pages — przygotowanie wdrożenia

Stan weryfikacji oficjalnej dokumentacji: 2026-12-04. To instrukcja do późniejszego wykonania, bez utworzonych zasobów. Nie wykonano zmian DNS ani wdrożeń. Przed rzeczywistą konfiguracją ponownie sprawdź źródła i warunki wyświetlane na koncie.

## Ustawienia docelowe

Po zakończeniu przebudowy i osobnym poleceniu konfiguracji:

1. W panelu Cloudflare wybierz tworzenie projektu **Pages** z integracją GitHub (nie Workers). Daj integracji dostęp tylko do repo biblioteki. Jedno repo obsługuje wszystkie tytuły.
2. Wybierz uzgodnioną główną gałąź produkcyjną. Obecnie reader ma develop i nie ma main; plan zakłada docelowo main, lecz jej utworzenie i ustawienie na GitHub wymaga osobnego kroku migracji. Nie wpisuj nieistniejącej gałęzi.
3. Framework preset: **None**. Root directory: korzeń repo. Build output directory: **public**. Build command: puste, jeśli panel pozwala; jeśli wymaga wartości, **exit 0** (bez generowania). Gotowe public/ musi już być w commicie.
4. Nie dodawaj environment secrets, bindings, Functions, Workers ani innych usług. Nie uruchamiaj npm/Pythona podczas deployu. Nie wybieraj Direct Upload zamiast wymaganej integracji Git.
5. Włącz automatyczne wdrożenia gałęzi produkcyjnej i podglądy wybranych gałęzi roboczych. PR z gałęzi tego samego repo pozwala sprawdzić podgląd przed scaleniem.

Dokumentacja [Static HTML](https://developers.cloudflare.com/pages/framework-guides/deploy-anything/) potwierdza hosting katalogu plików z opcjonalną komendą build. [Obsługa ścieżek](https://developers.cloudflare.com/pages/configuration/serving-pages/) obsługuje folderowe index.html; główny 404.html wyłącza fallback SPA.

## Limity i regulamin

Dla tego projektu istotne są: **500 builds miesięcznie**, jeden równoczesny build na Free, 20 minut czasu zadania, **20 000 plików** witryny i **25 MiB na pojedynczy zasób**. Brak generowania nie zwalnia wdrożeń Git z limitu uruchomień. Walidator ma sprawdzać liczbę i rozmiary gotowych plików; zmniejsz za duże ilustracje lub zoptymalizuj HTML, bez dodawania R2. [Źródło: limity Pages](https://developers.cloudflare.com/pages/platform/limits/).

Free nie gwarantuje niezmiennych limitów ani wieczystej bezpłatnej dostępności. Umowa obejmuje zakaz zbierania/przetwarzania danych kart na witrynie korzystającej z Free oraz wymagania zgodnego z prawem wykorzystania i praw do treści. Zwykły link do formularza hostowanego przez Stripe pozostawia dane kart poza biblioteką. W przejrzanych warunkach nie znaleziono ogólnego zakazu komercyjnej witryny na Pages Free; jest to ocena architektury na podstawie tych dokumentów, nie indywidualna zgoda Cloudflare. [Self-Serve Agreement, w szczególności 2.2, 2.6, 2.7](https://www.cloudflare.com/terms/).

Pages należy do Developer Platform, którego warunki dopuszczają hosting treści, nakładają odpowiedzialność za materiały/licencje i pozwalają ograniczyć zasoby lub zawiesić usługę. Nie utożsamiamy Pages ze zwykłym cache CDN ani nie traktujemy go jako magazynu prywatnych plików. [Developer Platform Service-Specific Terms](https://www.cloudflare.com/service-specific-terms-developer-platform/).

## Subdomena u obecnego dostawcy DNS

Wykonać dopiero po osobnym poleceniu:

1. Zapisz kopię aktualnych rekordów. Sprawdź, czy biblioteka nie ma już A/AAAA/CNAME lub przekierowania. Nie zmieniaj nameserverów, domeny głównej, bloga, poczty ani weryfikacji innych usług.
2. Najpierw w projekcie Pages → Custom domains → Set up a custom domain dodaj **biblioteka.mariadunkel.art**. Sam rekord DNS bez powiązania w panelu Pages nie wystarczy.
3. U obecnego dostawcy dodaj CNAME dla **biblioteka** do **rzeczywistej nazwy projektu.pages.dev** wskazanej przez Pages. Nie wpisuj schematu https, ścieżki ani wymyślonej nazwy projektu. Zastąp tylko kolidujące rekordy tej subdomeny po sprawdzeniu.
4. Poczekaj na aktywację domeny i certyfikatu; sprawdź HTTPS, obie trasy książki i działanie pozostałych witryn. Przy problemach sprawdź propagację, konflikty i CAA bez usuwania zabezpieczeń w ciemno.

Cloudflare potwierdza możliwość CNAME dla subdomeny bez przenoszenia całej strefy ani serwerów nazw. [Custom domains](https://developers.cloudflare.com/pages/configuration/custom-domains/).

## Rutynowe wydanie po konfiguracji usługi

1. Lokalnie wygeneruj i zweryfikuj całość zgodnie z publikowanie.md. Zatwierdź gotowe public/ wraz z danymi w gałęzi roboczej; sprawdź diff pod kątem niepublicznych plików.
2. Wyślij gałąź, utwórz PR i obejrzyj preview: katalog, okładki, karta, czytnik, linki, CSS/fonty, 404 i telefon. Podglądy są **domyślnie publiczne** i nie są schowkiem na niezatwierdzone materiały. Nie dodajemy dodatkowych usług do ochrony preview; w repo i preview mają być tylko materiały dopuszczone do ujawnienia.
3. Po akceptacji zmiany scal do głównej gałęzi. Pages wdraża commit automatycznie. Sprawdź wynik zadania, identyfikator commitu i witrynę przez HTTPS. Także produkcyjny adres pages.dev jest publiczny przed podłączeniem własnej subdomeny.
4. Zachowaj SHA wydania w Git. Po zmianie szablonów przebuduj lokalnie wszystkie karty, żeby nie pozostawić różnych układów. CI ma walidować wynik; nie naprawiać go niejawnie na hostingu.

[Preview deployments](https://developers.cloudflare.com/pages/configuration/preview-deployments/) opisuje podglądy gałęzi i ich publiczny dostęp. Weryfikacja rzeczywistej integracji Git i TLS pozostaje do wykonania po konfiguracji.

## Wycofanie

Jeśli produkcja jest błędna, po upoważnieniu do obsługi wdrożeń wybierz w Pages → Deployments poprzednie udane **wdrożenie produkcyjne** → Rollback to this deployment. Preview nie może być celem rollbacku. Potem przywróć zgodny stan repo przez git revert właściwego commitu, sprawdź i wyślij korektę; sam rollback w panelu nie zmienia Git i kolejny push może ponownie wdrożyć błędną wersję.

Wdrożenia podlegają retencji: 30 dni z wyjątkami dla 100 najnowszych i bieżącej produkcji. Usunięte wdrożenie nie jest dostępne do rollbacku. Jeśli nie ma go w panelu, odtwórz wersję z Git i wdroż gotowe pliki; nie zakładaj dostępności dawnych preview jako kopii zapasowej. [Rollbacks](https://developers.cloudflare.com/pages/configuration/rollbacks/), [retencja](https://developers.cloudflare.com/pages/platform/limits/).

Rollback do wersji zawierającej treść wycofaną z przyczyn prawnych jest niewłaściwy — zamiast niego przygotuj poprawioną wersję bez tej treści. Cofnięcie wydania nie usuwa książki z historii publicznego repo ani wszystkich dawnych adresów podglądu.
