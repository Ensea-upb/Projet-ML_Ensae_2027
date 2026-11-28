import argparse
import csv
from decimal import Decimal
from pathlib import Path


DOSSIER = Path(__file__).resolve().parent
SOURCE = DOSSIER / "ObesityDataSet_raw_and_data_sinthetic.csv"
SORTIE = DOSSIER / "obesity_prepare.csv"
A_ARRONDIR = ("Age", "FCVC", "NCP", "CH2O", "FAF", "TUE")
A_RETIRER = {"Height", "Weight"}
MARQUEURS_MANQUANTS = {"", "na", "n/a", "nan", "null", "none", "?"}


def traiter(source: Path, sortie: Path) -> None:
    if source.resolve() == sortie.resolve():
        raise ValueError("Choisir un fichier de sortie distinct du CSV brut.")

    with source.open(encoding="utf-8-sig", newline="") as fichier:
        lecteur = csv.DictReader(fichier)
        colonnes = lecteur.fieldnames or []
        lignes = list(lecteur)

    obligatoires = {*A_ARRONDIR, *A_RETIRER, "NObeyesdad"}
    if not obligatoires.issubset(colonnes):
        raise ValueError("Colonnes requises absentes du fichier source.")
    if not lignes or any(
        None in ligne or any(valeur is None or valeur.strip().casefold() in MARQUEURS_MANQUANTS
                             for valeur in ligne.values())
        for ligne in lignes
    ):
        raise ValueError("Le CSV brut doit contenir des lignes complètes.")

    codes = {}
    for colonne in A_ARRONDIR:
        valeurs = {Decimal(ligne[colonne]) for ligne in lignes}
        codes[colonne] = sorted(valeur for valeur in valeurs if valeur == valeur.to_integral_value())
        if not codes[colonne]:
            raise ValueError(f"Aucun entier observé pour {colonne}.")

    colonnes_sortie = [colonne for colonne in colonnes if colonne not in A_RETIRER]
    for ligne in lignes:
        for colonne in A_ARRONDIR:
            valeur = Decimal(ligne[colonne])
            # Si deux codes sont à la même distance, le plus petit est retenu.
            code = min(codes[colonne], key=lambda entier: abs(entier - valeur))
            ligne[colonne] = str(int(code))

    with sortie.open("w", encoding="utf-8", newline="") as fichier:
        ecrivain = csv.DictWriter(fichier, fieldnames=colonnes_sortie, extrasaction="ignore")
        ecrivain.writeheader()
        ecrivain.writerows(lignes)

    print(f"{len(lignes)} lignes, {len(colonnes_sortie)} colonnes inscrites dans {sortie}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Préparer le jeu de données Obesity Levels.")
    parser.add_argument("--source", type=Path, default=SOURCE)
    parser.add_argument("--sortie", type=Path, default=SORTIE)
    arguments = parser.parse_args()
    traiter(arguments.source, arguments.sortie)
