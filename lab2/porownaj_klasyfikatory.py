import argparse
import csv
from pathlib import Path
from statistics import median
from time import perf_counter
from zipfile import ZipFile

from joblib import dump
from scipy.sparse import save_npz
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix
from sklearn.naive_bayes import MultinomialNB
from sklearn.svm import LinearSVC
from threadpoolctl import threadpool_limits

from glupi_model_bazowy import NAZWA_MODELU, dopasuj_wagi, klasyfikuj
from policz_bloki import ngramy_tekstowe, wczytaj_wiadomosci


def zapisz_dane(katalog, nazwa, macierz, rekordy):
    save_npz(katalog / f"{nazwa}.npz", macierz)
    with (katalog / f"{nazwa}_etykiety.csv").open("w", encoding="utf-8", newline="") as plik:
        zapis = csv.writer(plik)
        zapis.writerow(("message_id", "label"))
        zapis.writerows((rekord["message_id"], rekord["label"]) for rekord in rekordy)


def czas_na_wiadomosc(przewidz, teksty):
    for tekst in teksty:
        przewidz(tekst)

    pomiary = []
    for _ in range(7):
        start = perf_counter()
        for tekst in teksty:
            przewidz(tekst)
        pomiary.append(1000 * (perf_counter() - start) / len(teksty))
    return median(pomiary)


def wypisz_wynik(nazwa, etykiety, przewidywania, czas_ms):
    tn, fp, fn, tp = confusion_matrix(etykiety, przewidywania, labels=["ham", "spam"]).ravel()
    trafnosc = (tp + tn) / len(etykiety)
    fpr = fp / (fp + tn)
    fnr = fn / (fn + tp)
    print(f"{nazwa}\t{tp}\t{fp}\t{tn}\t{fn}\t{trafnosc:.2%}\t{fpr:.2%}\t{fnr:.2%}\t{czas_ms:.4f}")


def main():
    parser = argparse.ArgumentParser(description="Porównuje trzy klasyfikatory TF-IDF z modelem bazowym.")
    parser.add_argument("archiwum", type=Path, help="Ścieżka do pliku lab-2-project.zip")
    parser.add_argument(
        "--wyniki",
        type=Path,
        default=Path(__file__).with_name("wyniki_klasyfikacji"),
        help="Katalog na macierze, etykiety i wytrenowane modele",
    )
    argumenty = parser.parse_args()

    with ZipFile(argumenty.archiwum) as archiwum:
        trening = list(wczytaj_wiadomosci(archiwum, "train.csv"))
        walidacja = list(wczytaj_wiadomosci(archiwum, "validation.csv"))
        wagi_bazowe = dopasuj_wagi(archiwum)

    teksty_trening = [rekord["text"] for rekord in trening]
    teksty_walidacja = [rekord["text"] for rekord in walidacja]
    etykiety_trening = [rekord["label"] for rekord in trening]
    etykiety_walidacja = [rekord["label"] for rekord in walidacja]

    wektoryzator = TfidfVectorizer(analyzer=ngramy_tekstowe, min_df=2)
    modele = {
        "Naiwny Bayes": MultinomialNB(alpha=1.0),
        "Regresja logistyczna": LogisticRegression(max_iter=1000, random_state=0),
        "Liniowy SVM": LinearSVC(max_iter=5000, random_state=0),
    }

    with threadpool_limits(limits=1):
        macierz_trening = wektoryzator.fit_transform(teksty_trening)
        macierz_walidacja = wektoryzator.transform(teksty_walidacja)
        print(f"Macierze TF-IDF: trening {macierz_trening.shape}, walidacja {macierz_walidacja.shape}")
        print("Model\tTP\tFP\tTN\tFN\tTrafność\tFPR\tFNR\tms/wiadomość")

        def przewidz_bazowo(tekst):
            return klasyfikuj(tekst, wagi_bazowe)[0]

        predykcje = [przewidz_bazowo(tekst) for tekst in teksty_walidacja]
        czas = czas_na_wiadomosc(przewidz_bazowo, teksty_walidacja)
        wypisz_wynik(NAZWA_MODELU, etykiety_walidacja, predykcje, czas)

        for nazwa, model in modele.items():
            model.fit(macierz_trening, etykiety_trening)
            predykcje = model.predict(macierz_walidacja)
            czas = czas_na_wiadomosc(
                lambda tekst: model.predict(wektoryzator.transform([tekst]))[0],
                teksty_walidacja,
            )
            wypisz_wynik(nazwa, etykiety_walidacja, predykcje, czas)

    argumenty.wyniki.mkdir(parents=True, exist_ok=True)
    zapisz_dane(argumenty.wyniki, "train", macierz_trening, trening)
    zapisz_dane(argumenty.wyniki, "validation", macierz_walidacja, walidacja)
    dump({"wektoryzator": wektoryzator, "modele": modele}, argumenty.wyniki / "modele.joblib", compress=3)


if __name__ == "__main__":
    main()
