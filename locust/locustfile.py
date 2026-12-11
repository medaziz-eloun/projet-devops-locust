"""Utilisateurs simulés de l'API FastAPI du TP pour les tests de charge Locust."""
import os
import random

from locust import HttpUser, between, events, task

CLE_API = os.getenv("CLE_API", "mysecretkey")
SEUIL_P95_MS = float(os.getenv("SEUIL_P95_MS", "500"))
SEUIL_ECHECS = float(os.getenv("SEUIL_ECHECS", "0.01"))


class UtilisateurApi(HttpUser):
    """Client qui enchaîne les appels de l'API avec une pause de 1 à 3 s."""

    wait_time = between(1, 3)

    @task(3)
    def accueil(self):
        """GET / : vérification que l'API répond."""
        self.client.get("/", name="GET /")

    @task(3)
    def addition(self):
        """GET /addition avec deux entiers aléatoires."""
        a, b = random.randint(0, 1000), random.randint(0, 1000)
        with self.client.get("/addition", params={"a": a, "b": b},
                             name="GET /addition", catch_response=True) as rep:
            if rep.status_code == 200 and rep.json().get("result a+b=") != a + b:
                rep.failure("résultat de l'addition incorrect")

    @task(2)
    def soustraction(self):
        """GET /soustraction avec deux entiers aléatoires."""
        a, b = random.randint(0, 1000), random.randint(0, 1000)
        self.client.get("/soustraction", params={"a": a, "b": b}, name="GET /soustraction")

    @task(2)
    def salutation(self):
        """GET /greeting avec un prénom."""
        self.client.get("/greeting", params={"name": random.choice(["Aziz", "Ayoub", "Ghassen"])},
                        name="GET /greeting")

    @task(2)
    def multiplication(self):
        """POST /multiply avec deux réels."""
        self.client.post("/multiply", json={"a": random.uniform(1, 100), "b": random.uniform(1, 100)},
                         name="POST /multiply")

    @task(1)
    def division(self):
        """POST /divide avec un diviseur non nul."""
        self.client.post("/divide", json={"a": random.uniform(1, 100), "b": random.uniform(1, 100)},
                         name="POST /divide")

    @task(1)
    def division_par_zero(self):
        """POST /divide avec b = 0 : l'erreur 400 est la réponse attendue."""
        with self.client.post("/divide", json={"a": 1, "b": 0},
                              name="POST /divide (b=0)", catch_response=True) as rep:
            if rep.status_code == 400:
                rep.success()
            else:
                rep.failure(f"400 attendu, {rep.status_code} reçu")

    @task(1)
    def renommage(self):
        """PUT /update sur un élément existant."""
        self.client.put(f"/update/{random.randint(1, 3)}", json={"nom": "renommé"},
                        name="PUT /update/[id]")

    @task(1)
    def securise(self):
        """GET /secure avec la bonne clé API."""
        self.client.get("/secure", headers={"api-key": CLE_API}, name="GET /secure")

    @task(1)
    def securise_mauvaise_cle(self):
        """GET /secure avec une mauvaise clé : l'erreur 401 est la réponse attendue."""
        with self.client.get("/secure", headers={"api-key": "mauvaise"},
                             name="GET /secure (mauvaise clé)", catch_response=True) as rep:
            if rep.status_code == 401:
                rep.success()
            else:
                rep.failure(f"401 attendu, {rep.status_code} reçu")


@events.quitting.add_listener
def verifier_seuils(environment, **_kwargs):
    """Fait échouer le test (code de sortie 1) si les seuils ne sont pas respectés."""
    total = environment.stats.total
    if total.num_requests == 0:
        return
    p95 = total.get_response_time_percentile(0.95)
    echecs = total.fail_ratio
    print(f"Seuils : p95 = {p95:.0f} ms (max {SEUIL_P95_MS:.0f}), "
          f"échecs = {echecs:.2%} (max {SEUIL_ECHECS:.0%})")
    if p95 > SEUIL_P95_MS or echecs > SEUIL_ECHECS:
        print("Résultat : ÉCHEC, seuil dépassé")
        environment.process_exit_code = 1
    else:
        print("Résultat : OK, seuils respectés")
        environment.process_exit_code = 0
