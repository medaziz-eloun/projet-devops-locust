"""Test de stress : +300 utilisateurs toutes les 30 s jusqu'à 3 000."""
import os
import sys

from locust import LoadTestShape

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from locustfile import UtilisateurApi, verifier_seuils


class Stress(LoadTestShape):
    """Paliers de 300, 600, … 3 000 utilisateurs, 30 s chacun."""

    palier = 30
    pas = 300
    maximum = 3000

    def tick(self):
        t = self.get_run_time()
        niveau = int(t // self.palier) + 1
        if niveau * self.pas > self.maximum:
            return None
        return niveau * self.pas, 100
