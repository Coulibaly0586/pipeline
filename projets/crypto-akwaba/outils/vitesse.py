"""Combien de mots de passe un seul cœur de ta machine peut-il essayer par seconde ?"""
import hashlib
import time

from argon2 import PasswordHasher


def par_seconde(essai, duree=2.0):
    n, debut = 0, time.perf_counter()
    while time.perf_counter() - debut < duree:
        essai(n)
        n += 1
    return n / duree


argon = PasswordHasher(time_cost=2, memory_cost=19456, parallelism=1)
md5 = par_seconde(lambda i: hashlib.md5(str(i).encode()).hexdigest())
lent = par_seconde(lambda i: argon.hash(str(i)))
print(f"MD5      : {md5:12,.0f} essais par seconde".replace(",", " "))
print(f"Argon2id : {lent:12,.0f} essais par seconde".replace(",", " "))
print(f"Argon2id est {md5 / lent:,.0f} fois plus lent".replace(",", " "))
