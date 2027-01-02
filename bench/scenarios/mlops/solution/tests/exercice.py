

def test_plus_de_prets_anterieurs_moins_de_risque(modele, jeux):
    _, _, evaluation = jeux
    client = evaluation.head(50).copy()
    fidele = client.assign(prets_anterieurs=client["prets_anterieurs"] + 3)
    assert modele.predict_proba(fidele)[:, 1].mean() < modele.predict_proba(client)[:, 1].mean()
