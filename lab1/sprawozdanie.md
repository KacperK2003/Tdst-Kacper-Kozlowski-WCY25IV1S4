# Sprawozdanie — Laboratorium 1

**Antigravity · Gemini 4 Argon · Low**  
**Antigravity · Gemini 4 Neon · Medium**

---

### 1. Jaki wynik zlecono, jakie zmiany były dozwolone i o jakie informacje do odbioru poproszono agenta?

W ramach etapu 1 zlecono wykonanie raportu dla danych zawartych w pliku `project/data/exercise.csv`. Zlecono agentowi zapisanie go w pliku `project/results/exercise-summary.json`. Zabroniona była zmiana kodu, danych oraz testów. Nakazano agentowi zachowanie zgodności z plikiem `README.md` dołączonym do projektu. Po wykonaniu raportu nakazano odczytanie jego zawartości. Dodatkowo zapytano o to, czy polecenia wykonywane są bezpośrednio na komputerze, na którym działa agent, czy wykonuje je inne środowisko udostępniane przez aplikację Antigravity.

Po wykonaniu raportu zlecono agentowi wykonanie testu zawartego w pliku `tests/test_report.py`.

W drugim etapie nakazano mu zmianę etykiety jednej z wiadomości. Zabroniono agentowi zmianę innych danych niż jednej etykiety. Następnie przedstawiono agentowi przewidywane nowe wartości oraz to, czy według przewidywań raport pozostanie aktualny. Zaproponowano również agentowi operacje potrzebne do sprawdzenia i ewentualnego poprawienia raportu. Następnie agent potwierdził przewidywania. Poproszono go o wykonanie operacji mających na celu aktualizację raportu. Agent wykonał skrypt jeszcze raz. Nakazano agentowi odczytać nowy raport oraz porównać go z przewidywaniem.

---

### 2. Jak powstał raport? Wskaż wejście, polecenie, narzędzie, środowisko wykonania i wynik procesu. Odwołaj się do załączonego `exercise-summary.json` i wyjaśnij podane w nim liczebności.

Raport powstał w wyniku uruchomienia skryptu `describe_data.py` przez agenta. Agent dostał polecenie, aby wykonać raport na podstawie danych wejściowych zawartych w pliku `project/data/exercise.csv`. Agent w pierwszej sesji wykonał polecenie PowerShell:

```powershell
py -3 describe_data.py --data data/exercise.csv --out results/exercise-summary.json
```

Aby wykonać to polecenie agent użył narzędzia `run_command`, które uruchamia lokalny terminal systemu (w tym przypadku PowerShell) i wykonuje w nim komendę. Proces tworzenia raportu wykonuje się zatem lokalnie na systemie użytkownika. Środowisko wykorzystane do wykonania skryptu podczas pierwszej sesji posiadało zainstalowanego Pythona w wersji 3.14 (podczas poprawiania w drugiej sesji użyto środowiska z Pythonem w wersji 3.15.2). Agent po wykonaniu się skryptu podał:

* Wynik procesu (kod wyjścia: `0` - sukces)
* Zawartość utworzonego raportu (załączony plik `exercise-summary.json`)

W raporcie po pierwszym etapie widniało, że:

* Liczba wiadomości `ham` wynosi **5** (tyle jest wiadomości z etykietą `ham`)
* Liczba wiadomości `spam` wynosi **3** (tyle jest wiadomości z etykietą `spam`)
* Łączna liczba wiadomości (`total_messages`) wynosi **8** (było 5 wiadomości `ham` oraz 3 `spam`, zatem 5 + 3 = 8)

Raport został wykonany ponownie w drugim etapie. Przez zmianę etykiety jednej wiadomości z `ham` na `spam` liczby wiadomości `ham` i `spam` się wyrównały (`ham`: 5 - 1 = 4; `spam`: 3 + 1 = 4). Łączna liczba wiadomości się nie zmieniła. Do ponownego wykonania raportu agent również użył komendy uruchamiającej program (podana w punkcie 5), tego samego narzędzia oraz wynik zwrócony przez proces był taki sam.

---

### 3. Który fragment dokumentacji lub kodu wyjaśniłeś? Podaj plik i miejsce, własne wyjaśnienie oraz mały przypadek: przewidywanie, sposób sprawdzenia i wniosek.

Kazano agentowi wyjaśnić funkcję describe(input_path) z pliku describe_data.py (linijki od 13 do 44). Funkcja ta przyjmuje argument `input_path`, który jest ścieżką do pliku z danymi wejściowymi. Funkcja najpierw czyta dane ze wskazanego pliku w formie surowych bajtów potrzebnych do obliczenia sumy kontrolnej przy użyciu algorytmu SHA-256 oraz w formie słowników Pythona zawierających `message_id` (identyfikator wiadomości), `text` (zawartość tekstowa wiadomości), `label` (etykieta). Po wczytaniu sprawdzane jest, czy pierwszy wiersz w pliku ma trzy kolumny. Dzięki temu wiadomo, czy plik ma zdefiniowane w nagłówku wszystkie 3 kolumny. Jeśli którejś kolumny nie ma lub są one ułożone w złej kolejności to wyrzucany jest wyjątek a program przerywa działanie. Funkcja następnie inicjalizuje liczniki danych typów wiadomości oraz tworzy zbiór (`set`), który ma przechowywać już sprawdzone wiadomości. W pętli sprawdzana jest każda wiadomość. Najpierw rekord jest sprawdzany pod kątem braku którejś wartości. Potem sprawdzane jest, czy id danego rekordu nie pojawiło się już w zbiorze sprawdzonych wcześniej wiadomości. Następnie sprawdzana jest wartość etykiety i inkrementowany jest odpowiedni licznik dla danej etykiety. Jeśli etykieta jest niepoprawna to program wyrzuca wyjątek. Dodatkowo program sprawdza, czy podczas analizy pliku wystąpił jakikolwiek rekord, czyli czy plik nie był pusty. Funkcja zwraca cały raport, czyli ścieżkę pliku z danymi wejściowymi, sumę kontrolną, łączną liczbę wiadomości, liczebność etykiet, informację o środowisku Pythona, ścieżkę roboczą.

**Przykład:**

Niech w zbiorze danych znajdują się dwie wiadomości:

* `message_id`: `"m-001"`, `text`: `"Subject: Hello"`, `label`: `"ham"`
* `message_id`: `"m-002"`, `text`: `"Subject: Offer"`, `label`: `" spam"`

W tym przykładzie druga wiadomość ma niepoprawną etykietę (zawiera dodatkową spację). Program analizując ten rekord wyrzuci wyjątek związany z nieobsługiwaną wartością etykiety. `"Error: Record X: label must be ham or spam."`.

**Sposób sprawdzenia** opierał się na przeczytaniu fragmentu kodu oraz na analizie działania kodu wraz z agentem. Po analizie kodu można było wyciągnąć wniosek. Najpierw przedstawiono agentowi przewidywania a następnie agent je zweryfikował poprzez dodatkowe uruchomienie programu na tymczasowym pliku z przykładowymi danymi. Agent po weryfikacji potwierdził przewidywane zachowanie programu.

**Wniosek:** Skrypt zgłasza błąd, jeśli napotka nieobsługiwaną etykietę. Błąd jest też zgłaszany, gdy różnica w etykiecie wynika ze znaku białego, więc program nie usuwa znaków białych.

---

### 4. Jak uruchomiono gotowy test, jaki był wynik i czego dotyczyło sprawdzenie?

Agent uruchomił narzędzie `run_command` oraz użył komendy:

```powershell
py -3 -m unittest discover -s tests -v
```

Komenda została wykonana lokalnie w PowerShellu. Agent poinformował o wyniku procesu równym `0` oraz podał informacje wypisane w PowerShellu o tym, że test został zaliczony:

```text
test_cli_writes_expected_counts (test_report.ReportTest.test_cli_writes_expected_counts)
The CLI saves a report for the intended input with counts 3 / 2 / 1. ... ok

----------------------------------------------------------------------
Ran 1 test in 0.138s

OK
```

Test przekazuje do programu mały zbiór testowy z 3 wiadomościami, z których 2 mają etykietę `ham` a 1 `spam`. Test przy użyciu asercji sprawdza:

* czy proces `describe_data.py` zakończył się bez błędu (czy zwrócił `0`),
* czy plik JSON z raportem został utworzony na dysku,
* czy raport wskazuje poprawny plik wejściowy,
* czy liczba wszystkich wiadomości w raporcie wynosi 3,
* czy etykiety zostały poprawnie policzone (czy są 2 etykiety `ham` i 1 `spam`).

---

### 5. Jaką etykietę zmieniono w etapie 2? Jakiej zmiany liczebności oczekiwałeś, jakie operacje wybrałeś i dlaczego? Porównaj wynik przed zmianą i po nowym wykonaniu.

Pierwszą operacją zleconą agentowi była zmiana etykiety wiadomości z `ham` na `spam`. Agent wykonał zmianę bezpośrednio w pliku z danymi używając narzędzia `edit_file`. Agent zmienił etykietę wiadomości o ID `exercise-001`. Przewidywano, że zmiana ta spowoduje, że raport przestanie być aktualny przez to, że zmieniła się liczebność wiadomości z danymi etykietami oraz zmieniona została suma kontrolna. Nie spodziewano się zmiany liczby wszystkich wiadomości. Zaproponowano agentowi sposób poprawienia raportu poprzez ponowne uruchomienie programu. Dzięki temu program sam zaktualizowałby raport dodając nowe liczebności oraz nową sumę kontrolną. Agent potwierdził przewidywania o niepoprawnych wartościach w raporcie oraz potwierdził nowe przewidywane wartości:

* Liczba wiadomości `ham` wynosi **4**
* Liczba wiadomości `spam` wynosi **4**
* Łączna liczba wiadomości (`total_messages`) wynosi **8**

Poproszono agenta o wykonanie zaproponowanej operacji potrzebnej do uzyskania i potwierdzenia aktualnego wyniku. Wykonane operacje to:

* Ponowne uruchomienie skryptu na zmodyfikowanych danych po to, aby skrypt mógł wczytać nowe dane oraz je ponownie sprawdzić, przeliczyć, obliczyć nowy skrót SHA-256:

```powershell
python describe_data.py --data data/exercise.csv --out results/exercise-summary.json
```

* Ponowne odczytanie nowo zapisanego pliku raportu w celu porównania nowego raportu z przewidywaniami.

**Porównanie wyników przed i po zmianie:**

| Pole w raporcie | Raport z Etapu 1 (przed zmianą) | Przewidywanie dla Etapu 2 | Końcowy raport z Etapu 2 (po zmianie) | Zgodność z przewidywaniem |
| :--- | :---: | :---: | :---: | :---: |
| `total_messages` | 8 | 8 | 8 | Zgodne |
| `label_counts.ham` | 5 | 4 | 4 | Zgodne |
| `label_counts.spam` | 3 | 4 | 4 | Zgodne |
