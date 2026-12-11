# Projet DevOps : tests de performance et de charge avec Locust

Application testée : l'API FastAPI des TP (`app/main.py`), lancée avec uvicorn.

## Structure

| Dossier / fichier | Contenu |
| --- | --- |
| `app/` | API FastAPI des TP, ses tests pytest et son Dockerfile |
| `locust/locustfile.py` | utilisateurs simulés (10 tâches pondérées) et contrôle des seuils |
| `locust/scenarios/` | formes de charge : `charge.py`, `stress.py`, `pic.py` |
| `resultats/` | rapports HTML, fichiers CSV et sorties console de chaque test (machine Linux, 2 vCPU) |
| `resultats_pc/` | mêmes tests exécutés sous Windows 11 (i7-13620H, 16 Go) avec `TESTER_SUR_CE_PC.bat` |
| `.github/workflows/ci.yml` | GitHub Actions : tests pytest puis test de charge court avec seuils, à chaque push |
| `.gitlab-ci.yml` | même pipeline pour GitLab CI |
| `*.bat` | lancement sous Windows |

## Lancer sous Windows

1. `INSTALLER.bat` : installe FastAPI, uvicorn et Locust
2. `LANCER_API.bat` (ou `LANCER_API.bat 2` pour 2 workers) : API sur http://127.0.0.1:8000
3. Dans une deuxième fenêtre :
   - `LOCUST_INTERFACE_WEB.bat` : interface web sur http://localhost:8089
   - ou `TEST_CHARGE.bat`, `TEST_STRESS.bat`, `TEST_PIC.bat` : tests sans interface, résultats dans `resultats/`

Pour tout lancer d'un coup (installation, tests unitaires, charge, stress, pic, contrôle des seuils, stress avec 2 workers) : `TESTER_SUR_CE_PC.bat`. Les résultats vont dans `resultats_pc/`.

## Lancer en ligne de commande

```bash
pip install -r app/requirements.txt -r locust/requirements.txt
cd app && uvicorn main:app --port 8000 &
cd locust
locust -f scenarios/charge.py --headless -H http://127.0.0.1:8000 --html ../resultats/charge/rapport.html --csv ../resultats/charge/charge
```

## Seuils

Le test échoue (code de sortie 1) si le 95e centile dépasse `SEUIL_P95_MS` (500 ms par défaut)
ou si le taux d'échec dépasse `SEUIL_ECHECS` (1 % par défaut).
