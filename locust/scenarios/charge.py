"""Test de charge : montée à 50 utilisateurs puis palier de 2 minutes."""
import os
import sys

from locust import LoadTestShape

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from locustfile import UtilisateurApi, verifier_seuils


class Charge(LoadTestShape):
    """0 → 50 utilisateurs en 30 s, palier jusqu'à 150 s."""

    def tick(self):
        t = self.get_run_time()
        if t < 30:
            return int(t / 30 * 50) + 1, 5
        if t < 150:
            return 50, 5
        return None
