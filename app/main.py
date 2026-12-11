"""API FastAPI du TP DevOps : opérations arithmétiques et gestion d'éléments."""
import socket

from fastapi import FastAPI, HTTPException, Header
from pydantic import BaseModel

app = FastAPI()

items = {1: "item 1", 2: "item 2", 3: "item 3"}


class Operandes(BaseModel):
    """Deux opérandes pour les opérations POST."""
    a: float
    b: float


class Item(BaseModel):
    """Élément identifié par son nom."""
    nom: str


def adresse_ip():
    """Renvoie l'adresse IP locale de la machine."""
    # adresse de l'interface qui sort vers Internet (aucun paquet n'est envoyé)
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]
    finally:
        s.close()


@app.get("/")
def root():
    """Vérifie que l'API répond."""
    return {"message": "it works !"}


@app.get("/addition")
def addition(a: int, b: int):
    """Additionne a et b."""
    return {"result a+b=": a + b, "developer": "Dev1"}


@app.get("/soustraction")
def soustraction(a: int, b: int):
    """Soustrait b de a."""
    return {"result a-b=": a - b, "developer": "Dev1"}


@app.get("/greeting")
def greeting(name: str):
    """Salue la personne et indique la machine qui répond."""
    return {"message": f"Hello, {name}", "developer": "Dev2",
            "hostname": socket.gethostname(), "IP": adresse_ip()}


@app.post("/multiply")
def multiply(op: Operandes):
    """Multiplie les deux opérandes."""
    return {"result a*b=": op.a * op.b, "developer": "Dev1"}


@app.post("/divide")
def divide(op: Operandes):
    """Divise a par b (erreur 400 si b = 0)."""
    if op.b == 0:
        raise HTTPException(status_code=400, detail="Division par zéro impossible")
    return {"result a/b=": op.a / op.b, "developer": "Dev2"}


@app.delete("/remove/{item_id}")
def remove(item_id: int):
    """Supprime un élément (erreur 404 s'il n'existe pas)."""
    if item_id not in items:
        raise HTTPException(status_code=404, detail="Élément introuvable")
    del items[item_id]
    return {"deleted": item_id, "developer": "Dev1"}


@app.put("/update/{item_id}")
def update(item_id: int, item: Item):
    """Renomme un élément (erreur 404 s'il n'existe pas)."""
    if item_id not in items:
        raise HTTPException(status_code=404, detail="Élément introuvable")
    items[item_id] = item.nom
    return {"id": item_id, "nom": item.nom, "developer": "Dev2"}


@app.get("/secure")
async def secure_endpoint(api_key: str = Header(...)):
    """Endpoint protégé par une clé API passée dans l'en-tête api-key."""
    if api_key != "mysecretkey":
        raise HTTPException(status_code=401, detail="Unauthorized")
    return {"message": "Welcome to the secure endpoint!"}
