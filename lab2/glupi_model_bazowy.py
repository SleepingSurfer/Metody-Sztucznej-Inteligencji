import argparse
from collections import Counter
from pathlib import Path
from zipfile import ZipFile

from policz_bloki import bloki_wiadomosci, policz_bloki, wczytaj_wiadomosci

NAZWA_MODELU = "głupi model bazowy"
LICZBA_CECH_SPAM = 50
LICZBA_CECH_HAM = 50


def dopasuj_wagi(archiwum):
    wystapienia, obecnosci, liczby_wiadomosci = policz_bloki(archiwum)
    wagi = {}
    for klasa, druga_klasa, licznik_progu, mianownik_progu, limit_cech, waga in (
        ("spam", "ham", 47, 20, LICZBA_CECH_SPAM, 1),
        ("ham", "spam", 11, 10, LICZBA_CECH_HAM, -1),
    ):
        licznik = wystapienia[klasa]
        ranking = sorted(licznik, key=lambda blok: (-licznik[blok], blok))
        wybrane = 0

        # Wspólny mianownik pozwala porównać odsetki bez zaokrągleń.
        for blok in ranking:
            w_klasie = obecnosci[klasa][blok] * liczby_wiadomosci[druga_klasa]
            w_drugiej = obecnosci[druga_klasa][blok] * liczby_wiadomosci[klasa]
            if mianownik_progu * w_klasie >= licznik_progu * w_drugiej:
                wagi[blok] = waga
                wybrane += 1
                if wybrane == limit_cech:
                    break
    return wagi


def klasyfikuj(tekst, wagi):
    glosy = [wagi.get(blok, 0) for blok in bloki_wiadomosci(tekst)]
    liczba_glosow = sum(abs(glos) for glos in glosy)
    wynik = sum(glosy) / liczba_glosow if liczba_glosow else 0.0
    return ("spam" if wynik > 0 else "ham"), wynik


def ocen_na_walidacji(archiwum, wagi):
    macierz = Counter()
    for rekord in wczytaj_wiadomosci(archiwum, "validation.csv"):
        przewidywanie, _ = klasyfikuj(rekord["text"], wagi)
        macierz[rekord["label"], przewidywanie] += 1
    return macierz


def main():
    parser = argparse.ArgumentParser(description=f"Klasyfikator spam/ham — {NAZWA_MODELU}.")
    parser.add_argument("archiwum", help="Ścieżka do pliku lab-2-project.zip")
    parser.add_argument("--wiadomosc", type=Path, help="Plik UTF-8 z treścią do klasyfikacji")
    argumenty = parser.parse_args()

    with ZipFile(argumenty.archiwum) as archiwum:
        wagi = dopasuj_wagi(archiwum)
        print(NAZWA_MODELU)
        if argumenty.wiadomosc is not None:
            tekst = argumenty.wiadomosc.read_text(encoding="utf-8-sig")
            etykieta, wynik = klasyfikuj(tekst, wagi)
            print(f"Klasa: {etykieta}; wynik: {wynik:+.3f}")
            return
        macierz = ocen_na_walidacji(archiwum, wagi)

    tp = macierz["spam", "spam"]
    fp = macierz["ham", "spam"]
    tn = macierz["ham", "ham"]
    fn = macierz["spam", "ham"]
    print(f"Cechy: {len(wagi)} (głosy: spam {sum(waga == 1 for waga in wagi.values())}, "
          f"ham {sum(waga == -1 for waga in wagi.values())})")
    print(f"TP: {tp}, FP: {fp}, TN: {tn}, FN: {fn}")
    print(f"FPR — ham uznany za spam: {fp / (fp + tn):.1%} ({fp}/{fp + tn})")
    print(f"FNR — spam uznany za ham: {fn / (fn + tp):.1%} ({fn}/{fn + tp})")


if __name__ == "__main__":
    main()
