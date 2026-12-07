import argparse
import csv
from collections import Counter
from io import TextIOWrapper
from zipfile import ZipFile


def tokenizuj(tekst):
    litery_i_spacje = "".join(
        znak if znak.isalpha() else " " for znak in tekst.lower()
    )
    return litery_i_spacje.split()


def policz_slowa(archiwum, nazwa_pliku, etykieta=None):
    licznik = Counter()
    with archiwum.open(f"project/data/{nazwa_pliku}") as plik:
        with TextIOWrapper(plik, encoding="utf-8-sig", newline="") as tekst_csv:
            for rekord in csv.DictReader(tekst_csv):
                if etykieta is not None and rekord["label"] != etykieta:
                    continue
                licznik.update(tokenizuj(rekord["text"]))
    return licznik


def main():
    parser = argparse.ArgumentParser(
        description="Wyświetla 15 najczęstszych słów w obu zbiorach oraz łącznie."
    )
    parser.add_argument("archiwum", help="Ścieżka do pliku lab-2-project.zip")
    parser.add_argument("--label", choices=("ham", "spam"), help="Filtr etykiety wiadomości")
    argumenty = parser.parse_args()

    with ZipFile(argumenty.archiwum) as archiwum:
        trening = policz_slowa(archiwum, "train.csv", argumenty.label)
        walidacja = policz_slowa(archiwum, "validation.csv", argumenty.label)

    if argumenty.label is not None:
        print(f"Etykieta: {argumenty.label}")
    for zbior, licznik in (
        ("train.csv", trening),
        ("validation.csv", walidacja),
        ("Łącznie", trening + walidacja),
    ):
        print(f"\n{zbior} ({sum(licznik.values())} wystąpień)")
        print(f"{'Słowo':<16} {'Liczba':>6}")
        for slowo, wystapienia in licznik.most_common(15):
            print(f"{slowo:<16} {wystapienia:>6}")


if __name__ == "__main__":
    main()
