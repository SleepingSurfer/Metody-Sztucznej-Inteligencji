import argparse
import csv
from collections import Counter
from io import TextIOWrapper
from zipfile import ZipFile

from policz_slowa import tokenizuj

LIMIT_WYNIKOW = 100


def wczytaj_wiadomosci(archiwum, nazwa_pliku):
    with archiwum.open(f"project/data/{nazwa_pliku}") as plik:
        with TextIOWrapper(plik, encoding="utf-8-sig", newline="") as tekst_csv:
            yield from csv.DictReader(tekst_csv)


def bloki_wiadomosci(tekst):
    temat, _, tresc = tekst.partition("\n")
    fragmenty = (temat.removeprefix("Subject:"), tresc) if temat.startswith("Subject:") else (tekst,)
    bloki = Counter()
    for fragment in fragmenty:
        slowa = tokenizuj(fragment)
        bloki.update((slowo,) for slowo in slowa)
        bloki.update(zip(slowa, slowa[1:]))
        bloki.update(zip(slowa, slowa[1:], slowa[2:]))
    return bloki


def ngramy_tekstowe(tekst):
    return (" ".join(blok) for blok in bloki_wiadomosci(tekst).elements())


def policz_bloki(archiwum):
    wystapienia = {"ham": Counter(), "spam": Counter()}
    obecnosci = {"ham": Counter(), "spam": Counter()}
    liczba_wiadomosci = Counter()

    for rekord in wczytaj_wiadomosci(archiwum, "train.csv"):
        etykieta = rekord["label"]
        liczba_wiadomosci[etykieta] += 1
        bloki = bloki_wiadomosci(rekord["text"])
        wystapienia[etykieta].update(bloki)
        obecnosci[etykieta].update(bloki.keys())

    return wystapienia, obecnosci, liczba_wiadomosci


def main():
    parser = argparse.ArgumentParser(
        description=f"Pokazuje {LIMIT_WYNIKOW} najczęstszych bloków od jednego do trzech słów w train.csv."
    )
    parser.add_argument("archiwum", help="Ścieżka do pliku lab-2-project.zip")
    argumenty = parser.parse_args()

    with ZipFile(argumenty.archiwum) as archiwum:
        wystapienia, obecnosci, liczba_wiadomosci = policz_bloki(archiwum)

    lacznie = wystapienia["spam"] + wystapienia["ham"]
    ranking = sorted(lacznie, key=lambda blok: (-lacznie[blok], blok))[:LIMIT_WYNIKOW]
    print(f"Wiadomości treningowe: spam {liczba_wiadomosci['spam']}, ham {liczba_wiadomosci['ham']}")
    print("Miejsce\tBlok\tSpam — wystąpienia\tSpam — wiadomości\tHam — wystąpienia\tHam — wiadomości")

    for miejsce, blok in enumerate(ranking, start=1):
        pola = [str(miejsce), " ".join(blok)]
        for etykieta in ("spam", "ham"):
            wiadomosci = obecnosci[etykieta][blok]
            odsetek = 100 * wiadomosci / liczba_wiadomosci[etykieta]
            pola.extend((str(wystapienia[etykieta][blok]), f"{wiadomosci} ({odsetek:.1f}%)"))
        print("\t".join(pola))


if __name__ == "__main__":
    main()
