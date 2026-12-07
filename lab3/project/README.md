# Prototyp lokalnego filtru antyspamowego (Laboratorium 3)

Lokalny prototyp klasyfikacji wiadomości e-mail na `spam` i `ham`, zaimplementowany na podstawie planu z Laboratorium 2 ([sprawozdanie z Labu 2](https://github.com/KacperK2003/Tdst-Kacper-Kozlowski-WCY25IV1S4/blob/main/lab2/sprawozdanie.md)) dla zbioru dydaktycznego Apache SpamAssassin (`data/`). Prototyp działa wyłącznie lokalnie, nie łączy się ze skrzynką pocztową i nie modyfikuje dostarczonych danych.

## Podejście (zgodne z planem)

- **Dane wejściowe**: `data/train.csv` (180 wiadomości: 120 `ham`, 60 `spam`) do uczenia oraz `data/validation.csv` (60 wiadomości: 40 `ham`, 20 `spam`) do oceny. Szczegóły i ograniczenia zbioru opisano w [data/README.md](data/README.md).
- **Reprezentacja tekstu**: zamiana liter na małe (`lowercasing`), połączenie tokenów słownych i 2-gramów znakowych z wagami `TF-IDF` (dopasowywane wyłącznie na `data/train.csv`).
- **Model**: regresja logistyczna z regularyzacją L2 (`LogisticRegression`), zwracająca prawdopodobieństwo klasy `spam` i etykietę wg konfigurowalnego progu decyzyjnego (domyślnie `0.5`).
- **Ocena**: macierz pomyłek (`TP`, `TN`, `FP`, `FN`) oraz miary `Precision`, `Recall` i `F1`.

## Wymagane zależności i instalacja

Wymagany jest Python 3 (projekt zweryfikowano na `Python 3.15.2` pod Windows) oraz pakiety z pliku [requirements.txt](requirements.txt):
- `scikit-learn`
- `joblib`
- `pytest`

Przygotowanie lokalnego środowiska wirtualnego (PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Uruchomienie

### 1. Cały przebieg (przygotowanie, uczenie, predykcja na walidacji i ocena)

```powershell
.\.venv\Scripts\python.exe -m src.run_pipeline
```

Opcjonalnie można zmienić próg decyzyjny (np. `--threshold 0.6`).

### 2. Uruchomienie poszczególnych etapów osobno

- **Tylko uczenie i zapis artefaktów** (na `data/train.csv`):
  ```powershell
  .\.venv\Scripts\python.exe -m src.train
  ```
- **Tylko ocena na `data/validation.csv` z zapisanego modelu** (bez ponownego uczenia):
  ```powershell
  .\.venv\Scripts\python.exe -m src.evaluate
  ```
- **Klasyfikacja pojedynczej nowej wiadomości z zapisanego modelu** (bez ponownego uczenia):
  ```powershell
  .\.venv\Scripts\python.exe -m src.predict --text "FREE cash offer!!! Click now!!!"
  ```
  Można również podać plik tekstowy przez `--text-file sciezka.txt` oraz własny próg przez `--threshold 0.6`.

### 3. Sprawdzenie niewiadomych z planu (eksperymenty porównawcze)

```powershell
.\.venv\Scripts\python.exe -m src.experiments
```

Skrypt nie modyfikuje danych w `data/` ani zapisanego modelu w `artifacts/` — zapisuje raport porównawczy do `outputs/experiments.json`.

### 4. Uruchomienie testów automatycznych

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

## Struktura projektu i lokalizacje wyników

```text
project/
├── data/                         # Oryginalne dane wejściowe (tylko do odczytu)
│   ├── train.csv
│   ├── validation.csv
│   ├── manifest.json
│   └── README.md
├── src/                          # Kod źródłowy prototypu
│   ├── data.py                   # Wczytywanie CSV i weryfikacja sum kontrolnych
│   ├── model.py                  # Reprezentacja TF-IDF, regresja logistyczna, zapis/odczyt artefaktów
│   ├── train.py                  # Skrypt uczenia modelu
│   ├── predict.py                # Predykcja z zapisanych artefaktów (CLI i helpery)
│   ├── evaluate.py               # Predykcja na validation.csv i wyliczenie metryk
│   ├── run_pipeline.py           # Pełny przebieg end-to-end
│   └── experiments.py            # Weryfikacja 4 niewiadomych z planu z Labu 2
├── tests/                        # Testy środowiska, danych, modelu, predykcji i przebiegu
├── artifacts/                    # Zapisane artefakty gotowe do ponownego użycia
│   ├── vectorizer.joblib         # Dopasowany przekształtnik TF-IDF (słowa + 2-gramy znakowe)
│   ├── model.joblib              # Wytrenowany model regresji logistycznej
│   └── metadata.json             # Parametry uczenia, liczba cech i próg decyzyjny
├── outputs/                      # Wyniki oceny na zbiorze walidacyjnym
│   ├── validation_predictions.csv # Przewidywania dla validation.csv (message_id, spam_probability, predicted_label)
│   ├── metrics.json              # Macierz pomyłek (TP, TN, FP, FN) oraz Precision, Recall, F1
│   └── experiments.json          # Raport porównawczy dla 4 niewiadomych z planu z Labu 2
└── requirements.txt              # Zależności Pythona
```
