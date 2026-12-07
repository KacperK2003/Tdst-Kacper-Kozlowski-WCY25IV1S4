# Sprawozdanie — Laboratorium 3

**Link do repozytorium:** [https://github.com/KacperK2003/Tdst-Kacper-Kozlowski-WCY25IV1S4](https://github.com/KacperK2003/Tdst-Kacper-Kozlowski-WCY25IV1S4)

**Antigravity · Gemini 4 Neon · Medium**

---

### 1. Delegacja

**Treść delegacji:**
Chciałbym, abyś zaimplementował projekt zapisany w planie z laboratorium 2. Podziel pracę na 5 etapów:
1. Przygotuj wirtualne środowisko Pythona, zainstaluj zaproponowane przez siebie biblioteki, przygotuj strukturę podfolderów.
2. Przygotuj reprezentację tekstu, uczenie modelu i zapis artefaktów zgodnie z planem.
3. Przygotuj ocenianie na zbiorze walidacyjnym i predykcję zgodnie z planem.
4. Przygotuj integrację przebiegu oraz zrób dokumentację.
5. Sprawdź, czy niewiadome wymienione w planie nie wpłyneły na ten plan.
Po każdym etapie sprawdź, czy etap wykonany zgodnie z planem daje poprawne wyniki. Następnie opisz mi co zrobiłeś i przed przejściem do następnego etapu zapytaj mnie o pozwolenie. Konsultuj się ze mną też, jeśli napotkałeś problem, przez który może być konieczna zmiana planu. Sprawdzenie realizuj w sposób taki, jak zaproponowałeś włącznie z uwzględnieniem mojej uwagi. Dodatkowo, masz zakaz modyfikowania danych ze zbioru lub otwierania linków z tego zbioru.

**Korekty:**
W trakcie delegacji nie wystąpiła potrzeba istotnej zmiany zlecenia lub planu.

---

### 2. Uzasadnienie organizacji pracy

Pracę oddelegowano w postaci jednego zlecenia poprzedzonego odpowiednimi wyjaśnieniami i doprecyzowaniami. W ramach tego jednego zlecenia powiedziano agentowi, aby podzielił swoją pracę na 5 etapów. Po każdym etapie agent miał konsultować się i prosić o pozwolenie na przejście dalej. Postać jednego zlecenia jest wystarczająca, aby agent wiedział, co jest głównym celem zadania. W ramach tego jednego zlecenia można podzielić jeden cel na kilka podpunktów. Zdecydowano się jednak pouczyć agenta, o tym żeby konsultował się po każdym wykonanym etapie, po to aby zachować pewną kontrolę nad tym co robi oraz aby mieć możliwość akceptacji bądź odrzuczenia wyników. Agent miał też się konsultować w przypadku napotkania problemów, które mogłyby sprawić, że należałoby zmienić plan. To kolejny sposób na zachowanie kontroli nad projektem.

1. W przypadku pierwszego etapu, feedback polegał na sprawdzeniu poprawności działania bibliotek Pythona potrzebnych do działania oraz sprawdzeniu integralności danych wejściowych. Sprawdzenie bibliotek było potrzebne ze względu na to, że są one wymagane do działania reszty programu, a sprawdzenie integralności danych potrzebne było, aby mieć pewność, że model nie będzie się uczyć na niepełnych, uszkodzonych danych.
2. W przypadku drugiego etapu sprawdzono, czy mechanizm tworzący słownik tokenów i 2-gramy znakowe poprawnie wybiera słowa, które należy użyć do trenowania modelu, czy poprawnie ignoruje nieznane słowa, czy poprawnie reprezentuje prawdopodobieństwo. Taki mechanizm sprawdzania jest adekwatny, ponieważ pozwala na wychwycenie dużej liczby rodzajów błędów w działaniu modułu uczenia modelu. Dodatkowo częścią sprawdzenia jest samo uruchomienie uczenia modelu. Jest to ostateczne sprawdzenie, czy program działa i czy poprawnie zapisuje artefakty w postaci gotowych wag modelu.
3. W trzecim etapie sprawdzono, czy model można uruchomić podając mu wagi, bez ponownego uczenia. Jest to ważne, ponieważ niepożądane jest ciągłe powtarzanie uczenia modelu, tylko należy już nauczony model wykorzystywać np. gdyby prototyp miał trafić na produkcję. Dodatkowo w tym etapie sprawdzono, czy zaproponowane metryki, w postaci ilości wyników True Positive, True Negative, False Positive, False Negative, Precision, Recall, F1, są liczone poprawnie. Źle policzone metryki mogłyby spowodować wyciągnięcie złych wniosków potrzebnych do sprawdzenia poprawności działania całego modelu.
4. Czwarty etap polegał na przygotowaniu integracji całego przebiegu i przygotowaniu dokumentacji. Wynikiem tego etapu był skrypt uruchamiający cały proces od uczenia modelu, po walidację i przykładowe użycie wraz z testami oraz dokumentacja pozwalająca zainstalować i uruchomić projekt. Ważną rzeczą do sprawdzenia było zatem uruchomienie skryptu odpowiadającego za cały przebieg. Pozwala to na sprawdzenie, czy cały proces jest spójny oraz czy działa poprawnie. Dodatkowo do uruchomienia można użyć dokumentacji. Jeśli w dokumentacji pojawi się błąd to uruchomienie testowe przy jej użyciu pozwoli go wyłapać. Dodatkowo uruchomiono pełen zestaw testów. Dzięki temu cała aplikacja została sprawdzona pod wieloma kątami.
5. Feedback do piątego etapu polegał na porównaniu działania programu po zmodyfikowaniu elementów, które były związane z niewiadomymi zaproponowanymi w planie. Dzięki temu można było sprawdzić, jak filtr antyspamowy mógłby się zachowywać, gdyby przyjęto inne założenia projektowe oraz pozwoliłoby znaleźć optymalne rozwiązanie, którym można by było zastąpić obecny plan.

---

### 3. Jeden moment wykorzystania feedbacku

**Wynik sprawdzenia z etapu 1 (pokazany przez agenta):**

```text
Wynik sprawdzenia (.\.venv\Scripts\python.exe -m pytest -v)
4 passed (0 failed):
tests/test_data.py::test_original_data_checksums_match_manifest PASSED
tests/test_data.py::test_train_and_validation_counts_and_disjointness PASSED
tests/test_env.py::test_running_in_project_venv PASSED
tests/test_env.py::test_required_libraries_import_and_smoke_pipeline PASSED
```

Feedback opierał się na testach sprawdzających sumę kontrolną danych, liczebność i poprawność danych wejściowych, działanie bibliotek poprzez testowy import oraz próba użycia ich funkcji na prostych przykładach. Z testu wynikało, że środowisko było poprawnie przygotowane, a zatem była podstawa do podjęcia decyzji o przejściu przez agenta do dalszego etapu implementacji projektu.

---

### 4. Rezultat i ograniczenia

- **Projekt:** [https://github.com/KacperK2003/Tdst-Kacper-Kozlowski-WCY25IV1S4/tree/main/lab3/project](https://github.com/KacperK2003/Tdst-Kacper-Kozlowski-WCY25IV1S4/tree/main/lab3/project)
- **README:** [https://github.com/KacperK2003/Tdst-Kacper-Kozlowski-WCY25IV1S4/blob/main/lab3/project/README.md](https://github.com/KacperK2003/Tdst-Kacper-Kozlowski-WCY25IV1S4/blob/main/lab3/project/README.md)
- **Wyniki:**
    - Metryki: [https://github.com/KacperK2003/Tdst-Kacper-Kozlowski-WCY25IV1S4/blob/main/lab3/project/outputs/metrics.json](https://github.com/KacperK2003/Tdst-Kacper-Kozlowski-WCY25IV1S4/blob/main/lab3/project/outputs/metrics.json)
    - Predykcje do walidacji: [https://github.com/KacperK2003/Tdst-Kacper-Kozlowski-WCY25IV1S4/blob/main/lab3/project/outputs/validation_predictions.csv](https://github.com/KacperK2003/Tdst-Kacper-Kozlowski-WCY25IV1S4/blob/main/lab3/project/outputs/validation_predictions.csv)
    - Wyniki eksperymentów na niewiadomych: [https://github.com/KacperK2003/Tdst-Kacper-Kozlowski-WCY25IV1S4/blob/main/lab3/project/outputs/experiments.json](https://github.com/KacperK2003/Tdst-Kacper-Kozlowski-WCY25IV1S4/blob/main/lab3/project/outputs/experiments.json)
    - Artefakty: [https://github.com/KacperK2003/Tdst-Kacper-Kozlowski-WCY25IV1S4/tree/main/lab3/project/artifacts](https://github.com/KacperK2003/Tdst-Kacper-Kozlowski-WCY25IV1S4/tree/main/lab3/project/artifacts)

Podczas pracy nie wystąpiło żadne odstępstwo od projektu.

Podczas sprawdzania wraz z agentem niewiadomych zaproponowanych w planie, których wynik mógł wpłynąć na projekt, zauważono, że zmiana tylko jednej niewiadomej miała nieznaczący wpływ na działanie filtra antyspamowego. Niewiadoma dotycząca metody reprezentacji tekstu, do której wykorzystywane są słownik tokenów oraz 2-gramy znakowe. Zmiana parametru `min_df=1` na `min_df=2` zmniejszyła ilość cech, ale zmiana wyniku polegała na tym, że liczba przypadków False Negative zmniejszyła się z 2 do 1. Jest to mała i niewiele wnosząca poprawa, dlatego zdecydowano się nie zmieniać działania projektu.

Do ograniczeń projektu można zaliczyć mały zbiór danych wejściowych. Przez to wynik sprawdzenia modelu nie może potwierdzić skutecznego filtrowania spamu na prawdziwej poczcie. Dodatkowo ograniczono projekt tylko do prototypu działającego lokalnie.