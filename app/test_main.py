"""Tests unitaires de l'API FastAPI du TP (TestClient, sans lancer de serveur)."""
from fastapi.testclient import TestClient

from main import app, items

client = TestClient(app)


def test_root():
    """GET / renvoie le message d'accueil."""
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "it works !"}


def test_addition():
    """GET /addition additionne a et b."""
    response = client.get("/addition", params={"a": 1, "b": 2})
    assert response.status_code == 200
    assert response.json()["result a+b="] == 3


def test_soustraction():
    """GET /soustraction soustrait b de a."""
    response = client.get("/soustraction", params={"a": 10, "b": 4})
    assert response.status_code == 200
    assert response.json() == {"result a-b=": 6, "developer": "Dev1"}


def test_soustraction_resultat_negatif():
    """Le résultat peut être négatif."""
    response = client.get("/soustraction", params={"a": 3, "b": 7})
    assert response.json()["result a-b="] == -4


def test_soustraction_parametre_invalide():
    """Un paramètre non entier est refusé par la validation (422)."""
    response = client.get("/soustraction", params={"a": "x", "b": 1})
    assert response.status_code == 422


def test_greeting():
    """GET /greeting salue la personne et donne le nom de la machine."""
    response = client.get("/greeting", params={"name": "Aziz"})
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Hello, Aziz"
    assert "hostname" in data and "IP" in data


def test_multiply():
    """POST /multiply multiplie les deux opérandes."""
    response = client.post("/multiply", json={"a": 4, "b": 2.5})
    assert response.json()["result a*b="] == 10.0


def test_divide():
    """POST /divide divise a par b."""
    response = client.post("/divide", json={"a": 9, "b": 3})
    assert response.json()["result a/b="] == 3.0


def test_divide_par_zero():
    """Une division par zéro renvoie une erreur 400."""
    response = client.post("/divide", json={"a": 1, "b": 0})
    assert response.status_code == 400


def test_update_et_remove():
    """PUT puis DELETE sur un élément existant, puis erreurs 404."""
    items[9] = "temporaire"
    response = client.put("/update/9", json={"nom": "modifié"})
    assert response.json() == {"id": 9, "nom": "modifié", "developer": "Dev2"}
    response = client.delete("/remove/9")
    assert response.json() == {"deleted": 9, "developer": "Dev1"}
    assert client.delete("/remove/9").status_code == 404
    assert client.put("/update/9", json={"nom": "x"}).status_code == 404


def test_read_root():
    """GET / répond 200 avec un champ message."""
    response = client.get("/")
    assert response.status_code == 200
    assert "message" in response.json()


def test_secure_avec_cle():
    """GET /secure avec la bonne clé API."""
    response = client.get("/secure", headers={"api-key": "mysecretkey"})
    assert response.status_code == 200
    assert response.json() == {"message": "Welcome to the secure endpoint!"}


def test_secure_mauvaise_cle():
    """GET /secure avec une mauvaise clé renvoie 401."""
    response = client.get("/secure", headers={"api-key": "x"})
    assert response.status_code == 401


def test_secure_sans_cle():
    """GET /secure sans en-tête renvoie 422."""
    assert client.get("/secure").status_code == 422
