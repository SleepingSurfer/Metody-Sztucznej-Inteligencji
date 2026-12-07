# Porównanie modeli klasyfikacji spamu

Wybranym modelem docelowym jest **liniowy SVM z TF-IDF**, zapisany pod kluczem `Liniowy SVM` w `wyniki_klasyfikacji/modele.joblib`. Uzasadnienie wyboru i wyniki znajdują się w `sprawozdanie.md`.

Bieżące wyniki raportuj dla `validation.csv`. Wyniki wytrenowanych klasyfikatorów porównuj z **głupim modelem bazowym** z pliku `glupi_model_bazowy.py` na tym samym zbiorze weryfikacyjnym.

Zamrożona konfiguracja bazowa ma po 50 cech dla `spam` i `ham`, z progami głosów odpowiednio 2,35× i 1,10×. Etykieta `spam` jest klasą pozytywną.

Podawaj FPR, FNR oraz liczby TP, FP, TN i FN. Na dostarczonym zbiorze weryfikacyjnym zamrożony model ma FPR 0,0% (0/40), FNR 0,0% (0/20) oraz 60 poprawnych klasyfikacji na 60 (100%).
