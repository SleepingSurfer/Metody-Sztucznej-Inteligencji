# Laboratorium 2 — plan klasyfikacji wiadomości e-mail

- **Repozytorium** — [SleepingSurfer/Metody-Sztucznej-Inteligencji](https://github.com/SleepingSurfer/Metody-Sztucznej-Inteligencji)
- **Aplikacja** — Codex Desktop na Windows
- **Model językowy i poziom rozumowania** — GPT-6.2 Sol, `xhigh` według metadanych sesji

[Polecenie Laboratorium 2](https://agents-ml-course-2026.czuba-przemyslaw.chatgpt.site/lab-2)

[Zapisy sesji Codexa w kolejności pracy](sesje/) · [Mini-obrona i rozmowa o oddaniu](sesje/05-rollout-2026-12-07T23-55-56-01a25238-9917-77e1-b45a-cded2c841251_01a252b8-9032-78a1-a5b9-6bde4db2d324.jsonl)

## 1. Cel i zakres

Lokalny prototyp ma przypisywać wiadomości do klasy `spam` lub `ham` na podstawie tematu i treści. Wynikiem jest etykieta, którą można pokazać użytkownikowi lub dołączyć do raportu. Prototyp pracuje na wiadomościach przekazanych w pliku, bez podłączania do skrzynki ani usuwania poczty.

Jeden rekord CSV odpowiada jednej wiadomości. Pole `text` dostarcza tekstu, `label` dostarcza poprawnej odpowiedzi do uczenia i oceny, a `message_id` pozwala powiązać wiadomość z wynikiem. `train.csv` zawiera 180 wiadomości, w tym 60 spamów. `validation.csv` zawiera 60 wiadomości, w tym 20 spamów. Kontrola wykazała kompletne pola, unikalne identyfikatory i zgodność sum kontrolnych z manifestem. Znormalizowane treści były unikalne w całej paczce. Plan korzysta z dostarczonego podziału danych.

## 2. Wybrane podejście i uzasadnienie

Do odczytu użyję parsera CSV obsługującego UTF-8 i tekst wielowierszowy. Temat oraz treść podzielę osobno na ciągi liter i sprowadzę do małych liter. Następnie utworzę bloki od jednego do trzech kolejnych słów. Zachowam bloki występujące w co najmniej dwóch wiadomościach treningowych, aby oprzeć słownik na powtarzających się przykładach.

Wektor **TF-IDF** zapisuje częstość i rzadkość bloków, z uwzględnieniem kolejności słów wewnątrz bloku. Przykładowo `for free` jest osobną cechą obok `free`. Zliczenia pokazały, że słowa takie jak `the` i `to` są bardzo częste w obu klasach. TF-IDF pozwala ograniczyć wpływ słów obecnych w wielu wiadomościach. Taki zapis pomija wielkość liter, interpunkcję i kolejność wykraczającą poza blok. W przeprowadzonej próbie uzyskano 9886 cech. [Przykład klasyfikacji tekstu w scikit-learn](https://scikit-learn.org/stable/auto_examples/text/plot_document_classification_20newsgroups.html)

Wybranym rozwiązaniem jest **liniowy SVM z TF-IDF**. SVM może pracować na rzadkiej macierzy cech i uczy się z oznaczonych wiadomości, jak oddzielić klasy. Alternatywą jest prosty model regułowy, który głosuje na podstawie obecności 50 cech `spam` i 50 cech `ham` przy progach 2,35× i 1,10×.

Przy dostępnych zasobach wybieram SVM, bo użytkownik może więcej stracić na przeoczeniu prawidłowej wiadomości niż na otrzymaniu spamu. SVM miał mniej fałszywych alarmów w każdej większej próbie, choć w dwóch próbach SpamAssassin przepuszczał więcej spamu. W przykładzie z mini-obrony, przy założeniu kosztu 3 za fałszywy alarm i 1 za przepuszczony spam, obliczenie z pomocą agenta dało koszt 542 dla modelu bazowego i 467 dla SVM. Wybór zależy od kosztu obu błędów w danym zastosowaniu. Model regułowy pozostaje szybszą alternatywą przy ograniczonych zasobach.

## 3. Kroki planu i ich zależności

| Krok | Wejście i czynność | Wynik potrzebny dalej |
|---|---|---|
| 1. Odczyt | Odczytać oba CSV i sprawdzić pola, identyfikatory oraz etykiety. | Dwa osobne zbiory rekordów z zachowanym podziałem. |
| 2. Przygotowanie cech | Z tekstu w `train.csv` utworzyć bloki i dopasować słownik oraz wagi TF-IDF. | Wektory treningowe oraz dopasowany wektoryzator. |
| 3. Uczenie | Przekazać SVM wektory treningowe i odpowiadające im etykiety `spam` i `ham`. | Dopasowany klasyfikator, zapisany razem z wektoryzatorem. |
| 4. Przewidywanie | Zamienić tekst nowej wiadomości na wektor za pomocą zapisanego wektoryzatora i przekazać go klasyfikatorowi. | Przewidziana etykieta. Przy ocenie zachować także `message_id`. |
| 5. Ocena | Połączyć przewidywania dla `validation.csv` z etykietami tych samych wiadomości po `message_id`. | Macierz pomyłek i miary opisujące oba rodzaje błędów. |

Wytrenowany SVM i wektoryzator są zapisane w [pakiecie modeli](wyniki_klasyfikacji/modele.joblib) pod kluczami `modele["Liniowy SVM"]` i `wektoryzator`. Kod wariantu regułowego znajduje się w [glupi_model_bazowy.py](glupi_model_bazowy.py).

## 4. Planowana ocena

Na `validation.csv` użyję wektoryzatora i modelu dopasowanych na `train.csv`. Klasyfikator otrzyma wektor utworzony z tekstu, a etykieta posłuży do sprawdzenia decyzji po przewidywaniu. Dla obu porównywanych modeli klasą pozytywną jest `spam`.

- **FPR** to odsetek zwykłych wiadomości błędnie oznaczonych jako spam. Pokazuje, jak często użytkownik mógłby przeoczyć prawidłowy e-mail.
- **FNR** to odsetek spamów błędnie oznaczonych jako zwykła poczta. Pokazuje, jaka część spamu trafiłaby do skrzynki odbiorczej.

Podam też liczby TP, FP, TN i FN oraz trafność. Na dostarczonej walidacji zwykła poczta stanowi dwie trzecie zbioru, więc potrzebne są osobne miary obu rodzajów błędów.

Jeśli otrzymam 200 nowych wiadomości z etykietami do doboru progu decyzji SVM, podzielę je na 150 do doboru progu i 50 do końcowego sprawdzenia. Wiadomości rozdzielę losowo w obrębie klas, aby zachować proporcje `spam` i `ham`. Na pierwszej części ustalę próg na podstawie wyników już dopasowanego SVM, a na drugiej raz ocenię wybrany próg.

## 5. Niewiadome i możliwe korekty

| Niewiadoma | Sposób sprawdzenia | Możliwa korekta |
|---|---|---|
| Czy SVM zachowa niski FPR na współczesnej poczcie? | Ocenić zamrożony model na osobnej, nowszej próbce z etykietami, po sprawdzeniu powtórzeń względem użytych danych. | Jeśli wzrośnie liczba fałszywych alarmów, sprawdzić wyższy próg oznaczania spamu na osobnej próbce do doboru progu. Na kolejnej próbce porównać FPR i FNR. |
| Czy pary i trójki słów pomagają w klasyfikacji? | Porównać dwa warianty TF-IDF na tych samych wiadomościach. Jeden obejmuje pojedyncze słowa, a drugi także pary i trójki. W obu próbach użyć tego samego podziału, ustawień SVM i miar oceny. | Jeśli pojedyncze słowa dadzą podobne błędy przy mniejszym koszcie, uprościć reprezentację. |
| Jak długo prototyp będzie klasyfikował długie wiadomości przy planowanym obciążeniu? | Zmierzyć czas od tekstu do decyzji i szczytową pamięć na docelowym sprzęcie, z uwzględnieniem różnych długości wiadomości. | Jeżeli koszt okaże się za wysoki, sprawdzić mniejszy słownik TF-IDF i ponownie porównać czas oraz oba rodzaje błędów. |

## Dotychczasowe próby wspierające wybór

Na `validation.csv` model bazowy uzyskał 60/60 poprawnych decyzji, liniowy SVM 59/60, regresja logistyczna 56/60, a naiwny Bayes 48/60. Wynik modelu bazowego dotyczy walidacji, z której korzystano wcześniej przy doborze jego ustawień.

Następnie porównano zamrożony model bazowy i SVM na 7020 dodatkowych wiadomościach po odrzuceniu wykrytych duplikatów i wiadomości z laboratorium.

| Zbiór | Liczba wiadomości | FPR bazowego | FPR SVM | FNR bazowego | FNR SVM |
|---|---:|---:|---:|---:|---:|
| SpamAssassin, pozostałe wiadomości z pierwotnych archiwów | 2686 | 3,46% | 0,04% | 16,84% | 25,13% |
| SpamAssassin, trudniejsze przykłady `ham` i osobna partia spamu | 1475 | 44,96% | 17,23% | 17,87% | 27,81% |
| Ling-Spam | 2859 | 44,27% | 6,83% | 13,32% | 11,79% |

W tych próbach model bazowy klasyfikował około 2,8–4,3 razy szybciej i zużył szczytowo 40,5 MiB RAM wobec 162,9 MiB dla SVM. Pomiary wykonano lokalnie na korpusach historycznych. [SpamAssassin](https://spamassassin.apache.org/old/publiccorpus/readme.html) · [Ling-Spam](https://nlp.cs.aueb.gr/en/software_data.html)
