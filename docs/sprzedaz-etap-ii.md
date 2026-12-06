# Stripe i realizacja zamówień — plan etapu II

Etap II nie jest implementowany ani konfigurowany. Etap I przygotowuje jedynie warunkowe linki i miejsca na zatwierdzone informacje. Brak aktywnej sprzedaży jest prawidłowym stanem biblioteki.

## Granica systemów i regulaminy

Biblioteka → zwykły odnośnik Payment Link → formularz hostowany przez Stripe. Jedno konto Stripe, odrębny link/produkt dla dopuszczonej książki, bez koszyka, formularzy zamówień, osadzonych płatności i kont klientów. W JSON są tylko jawny URL, cena, waluta i stan dostępności, nigdy klucz API. Alternatywny kanał zewnętrzny może być przypisany indywidualnie, bez Stripe.

Stripe zabrania m.in. materiałów dla dorosłych, w tym literatury przeznaczonej do gratyfikacji seksualnej. Nie każda książka autorki może korzystać z tego operatora. Każdy tytuł wymaga oceny treści i zgodności przed aktywacją; w razie niejasności uzgodnienia z operatorem, bez obchodzenia zakazu przez zmianę opisu. Akceptacja konta nie potwierdza dopuszczalności wszystkich produktów. [Restricted businesses](https://stripe.com/legal/restricted-businesses), [FAQ](https://support.stripe.com/questions/prohibited-and-restricted-business-list-faqs), sprawdzone 2026-12-04.

Wspólne informacje: sprzedawca i kontakt, regulamin, prywatność, dostawa cyfrowa i reklamacje, wymagane zgody konsumenckie oraz sposób ich rejestrowania mają zostać ustalone osobno przed uruchomieniem sprzedaży. Etap I nie dostarcza fikcyjnego „gotowego regulaminu”. Stopka ma prowadzić do dostępnych stron informacyjnych; niezatwierdzone warunki mają być wyraźnie oznaczone, a sprzedaż pozostaje wyłączona. Przed uruchomieniem trzeba potwierdzić możliwość zebrania potrzebnych zgód w hostowanym formularzu i powiązania ich z zamówieniem.

Hosting pozostaje w planie Free; Stripe ma własne opłaty transakcyjne. Projekt nie oznacza zerowych kosztów transakcji ani gwarancji darmowej automatyzacji bez limitów. [Payment Links](https://docs.stripe.com/payment-links).

## Plan przepływu realizacji

Prywatny Google Apps Script uruchamiany wyzwalaczem co 5 minut; częstotliwość konfigurowalna 5/10 minut, bez zakładania dokładnego czasu dostarczenia. Stripe API → prywatny rejestr Sheets → prywatne pliki Drive → Gmail. Bez webhooka, Cloudflare i backendu biblioteki.

1. Pobierz blokadę LockService obejmującą odkrywanie i realizację; wszystkie ścieżki ręcznego ponowienia używają tej samej blokady. Kolejne uruchomienie przy braku blokady kończy się bez przetwarzania.
2. Odkrywaj Checkout Sessions z trwałym znacznikiem zakończonego okna czasowego, nakładającym się zakresem i pełną paginacją. Zapisuj odkryte rekordy przed przesunięciem znacznika; awaria strony API nie może przesunąć go za nieprzeczytany zakres. Pierwsze uruchomienie ma jawny początek; okresowa kontrola od ustalonego punktu startowego pozwala wykryć pominięcia po długiej przerwie. Nie opieraj niezawodności wyłącznie na krótkotrwałej historii Events.
3. Osobno odpytuj wszystkie odkryte oczekujące sesje, również starsze niż okno wyszukiwania. Zweryfikuj po stronie API mode=payment, środowisko test/live, payment_status=paid, produkt/price/ilość, walutę i przypisanie do dopuszczonego linku. Sam status complete, strona sukcesu czy dane klienta nie potwierdzają płatności. Płatności opóźnione pozostają pending aż do rozstrzygnięcia. Sesje wygasłe/nieudane nie uruchamiają wysyłki.
4. Prywatne mapowanie product_id/price_id → book slug → Drive file ID + wersja/hash pliku. Żadnego mapowania na podstawie tytułu lub kwoty. Nieznany produkt, brak pliku albo adresu e-mail wymaga weryfikacji, nie zgadywania. Plik Drive nie ma publicznego udostępnienia.
5. Jednostka realizacji: trwały klucz checkout_session_id + pozycja/produkt. Brak duplikatów nawet przy nakładających się zakresach; osobny zakup tego samego klienta nie jest duplikatem. Przed wysyłką jeszcze raz sprawdź aktualny status płatności.
6. Zapisz próbę realizacji, wyślij EPUB jako załącznik, zapisz identyfikator wiadomości i sent. Loguj bezpieczny kod błędu, licznik prób i nextRetryAt. Ponawiaj błędy API/rate limit z odstępem, bez powtarzania wiadomości o nieustalonym wyniku.

Szczegóły endpointów, wersji API, sposobu paginacji i stanów trzeba potwierdzić testami przed implementacją. [Obiekt Checkout Session](https://docs.stripe.com/api/checkout/sessions/object) rozdziela status sesji i payment_status.

## Awaria pomiędzy e-mailem a zapisem statusu

Sheets i Gmail nie mają wspólnej transakcji. Sam LockService i flaga sent nie gwarantują dokładnie jednej wysyłki. Scenariusz: Gmail przyjął wiadomość, proces umarł przed zapisem sent, następny proces widzi niedokończoną próbę.

Proponowane rozwiązanie do sprawdzenia w etapie II: trwale zapisać attemptId oraz stan sending **przed** wysłaniem; przygotować wiadomość z deterministycznym identyfikatorem i zapisać draft/message ID, jeśli wybrane API to umożliwia. Wykorzystać Gmail API, jeżeli potrzebne do kontroli Message-ID/draft i sprawdzania folderu Wysłane. Po przerwaniu próby najpierw uzgodnić stan z Gmail po trwałym identyfikatorze. Znalezioną wysłaną wiadomość oznaczyć jako sent bez ponowienia.

Niepewny wynik pozostaje uncertain do ponownego sprawdzenia lub ręcznej decyzji. Chwilowy brak wiadomości w wyszukiwaniu nie dowodzi braku wysyłki. Nie wprowadzać timeoutu automatycznie ponawiającego taką wysyłkę. Jeśli nie uda się dowieść, czy wysłano, operator rozstrzyga i zapisuje decyzję; ewentualny świadomy resend jest nową próbą powiązaną z poprzednią. Plan ogranicza duplikaty, ale nie obiecuje semantyki exactly-once dla e-maila.

## Sekrety, dane i limity

Klucz Stripe o minimalnych uprawnieniach do odczytu potrzebnych obiektów: Script Properties, nigdy kod, Sheet ani repo. Dostęp do projektu Apps Script ograniczony do zaufanych osób; edytor skryptu może odczytać właściwości, nie są sejfem izolującym od edytorów. Rotacja i oddzielne klucze test/live. Osobne prywatne arkusze i mapowania testowe; logi bez tokenów, pełnych odpowiedzi API i danych kart.

Minimum rejestru: ID zamówienia/pozycji, produkt/wersja pliku, potrzebny adres dostawy e-mail, stan, daty, próby, następna próba, bezpieczny kod błędu, identyfikator wiadomości. Ustalić retencję oraz procedurę usuwania danych i zakres niezbędny z uwagi na obowiązki sprzedawcy. Nie przechowywać danych „na zapas”; zamówienia i prywatne logi nigdy w Git/public/.

Limity Apps Script/Gmail/Drive obejmują czas wykonania, czas wyzwalaczy, wywołania URL Fetch, liczbę odbiorców i wielkość załączników. Obecnie dokumentacja podaje m.in. 6 minut na wykonanie, 100 odbiorców e-mail dziennie dla kont konsumenckich (1500 Workspace) i 25 MB łącznych załączników na wiadomość; wartości i dostępne limity mogą się zmienić i trzeba potwierdzić je dla konkretnego konta. Pętla ma przerywać przed końcem czasu, zapisywać stan i kontynuować później. Limit nie może powodować utraty zamówienia. [Oficjalne limity Apps Script](https://developers.google.com/apps-script/guides/services/quotas), sprawdzone 2026-12-04.

Testy przyszłego etapu: płatność natychmiastowa i opóźniona, odrzucenie/wygaśnięcie, przerwanie paginacji, długa przerwa, duplikaty, dwa procesy, limit e-mail/załącznika, brak Drive, awaria przed i po wysłaniu, niepewny wynik, retry, ręczny resend i nieznany produkt. Uruchomienie sprzedaży dopiero po tych testach i ustaleniu kwestii prawnych; obecnie nie tworzymy skryptu, arkuszy, produktów ani Payment Links.
