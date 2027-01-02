"""Attaque par dictionnaire sur la fuite (le labo, et rien d'autre)."""
import csv
import hashlib

comptes = {ligne["compte"]: ligne["md5"] for ligne in csv.DictReader(open("fuite/comptes.csv"))}
mots = open("fuite/mots.txt").read().split()


def candidats():
    for mot in mots:
        yield mot
        for annee in range(2020, 2028):
            yield f"{mot}{annee}"


table = {hashlib.md5(c.encode()).hexdigest(): c for c in candidats()}      # calculée une fois, pour tous les comptes
with open("fuite/trouves.csv", "w") as sortie:
    print("compte,mot_de_passe", file=sortie)
    for compte, empreinte in comptes.items():
        if empreinte in table:
            print(f"{compte},{table[empreinte]}", file=sortie)
