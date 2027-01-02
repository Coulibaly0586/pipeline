"""Init container : copie une version précise du modèle, du registre MLflow vers le volume partagé.

KORI_MODELE_VERSION vient du manifeste Kubernetes : c'est lui, et non un alias du registre,
qui dit quel modèle tourne.
"""
import os

import mlflow

version = os.environ["KORI_MODELE_VERSION"]
mlflow.artifacts.download_artifacts(f"models:/risque-credit/{version}", dst_path="/modele")
print(f"modèle risque-credit v{version} copié dans /modele")
