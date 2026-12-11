"""Test de pic : 20 utilisateurs, pic soudain à 400, puis retour à 20."""
import os
import sys

from locust import LoadTestShape

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from locustfile import UtilisateurApi, verifier_seuils


class Pic(LoadTestShape):
    """20 utilisateurs 30 s, 400 utilisateurs 40 s, 20 utilisateurs 30 s."""

    etapes = [(30, 20, 20), (70, 400, 200), (100, 20, 50)]

    def tick(self):
        t = self.get_run_time()
        for fin, utilisateurs, vitesse in self.etapes:
            if t < fin:
                return utilisateurs, vitesse
        return None
