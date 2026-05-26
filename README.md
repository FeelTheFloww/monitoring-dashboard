# Tableau de bord de supervision

## Couverture de tests
![Couverture](https://devops.telecomste.fr/fise2-projet-devops/2026/group4/monitoring_dashboard/badges/main/coverage.svg)
## Statut du pipeline
![Statut du pipeline](https://devops.telecomste.fr/fise2-projet-devops/2026/group4/monitoring_dashboard/badges/main/pipeline.svg)

Le tableau de bord de supervision est une interface web qui affiche, en temps
réel, l'état de santé de plusieurs serveurs surveillés par l'[Agent](https://devops.telecomste.fr/fise2-projet-devops/2026/group4/monitoring_server).

Il interroge l'API HTTP de chaque agent et présente des graphiques, des jauges
et des tableaux de bord permettant à un opérateur d'évaluer l'état d'un parc
de serveurs en un coup d'œil.

## Fonctionnalités

- **Vue d'ensemble** : grille multi-serveurs résumant le nom, le nom d'hôte,
  l'IP, l'état de santé et l'utilisation moyenne CPU/RAM de chaque serveur.
- **Vues par serveur** : Santé système (jauges CPU/RAM/disque, caractéristiques
  du processeur, graphiques d'historique), Utilisation du disque, Trafic réseau,
  Processus actifs et statistiques des journaux WordPress.
- **Alertes et gestion des erreurs** : alertes et erreurs de connexion
  transversales ; un serveur inaccessible ne fait jamais planter le tableau
  de bord.
- **Paramètres** : ajout et suppression de serveurs dynamiquement (par URL) et
  personnalisation de la fréquence de rafraîchissement.
- **Rafraîchissement automatique** : le tableau de bord interroge chaque serveur
  en parallèle à un intervalle configurable.

## Prérequis

- Python >= 3.13
- L'[Agent](https://devops.telecomste.fr/fise2-projet-devops/2026/group4/monitoring_server)
  de supervision lancé sur chaque serveur à surveiller.

## Installation

1. Cloner le dépôt et se placer dedans :

```sh
git clone https://devops.telecomste.fr/fise2-projet-devops/2026/group4/monitoring_dashboard.git
cd monitoring_dashboard
```

2. Créer et activer un environnement virtuel :

```sh
python3 -m venv .venv
source .venv/bin/activate
```

3. Installer les dépendances de production :

```sh
pip install -r requirements.txt
```

4. (Optionnel) Installer les dépendances de développement (tests, lint, couverture) :

```sh
pip install -r requirements.dev.txt
# ou via le Makefile :
make environment
```

## Utilisation

Lancer le tableau de bord :

```sh
make run
# ou
python3 app.py
```

Puis ouvrir http://localhost:8050 dans votre navigateur.

Pour connecter des serveurs, accéder à la section **Paramètres** et ajouter
chaque agent via son URL de base, par exemple `http://mon-serveur.exemple.com:8000`.

## Diagnostic de connexion aux agents

Le tableau de bord affiche un serveur en erreur lorsque son agent HTTP ne
répond pas. Avant de chercher un problème côté interface, vérifier que l'agent
est bien joignable depuis la machine qui lance le dashboard.

Sur Windows :

```powershell
Test-NetConnection <hostname> -Port 8080
Invoke-WebRequest http://<hostname>:8080/health
Invoke-WebRequest http://<hostname>:8080/metrics/v1/system/info
```

Sur Linux/macOS :

```sh
nc -vz <hostname> 8080
curl http://<hostname>:8080/health
curl http://<hostname>:8080/metrics/v1/system/info
```

Si le ping fonctionne mais que la connexion TCP au port 8080 échoue, le serveur
est accessible mais l'agent n'écoute probablement pas sur ce port, n'est pas
lancé, ou le port n'est pas exposé par Docker. Dans ce cas, se connecter au
serveur cible et vérifier le conteneur de l'agent :

```sh
docker ps
curl http://localhost:8080/health
```

Repères de ports :

- `8050` : port du dashboard Dash.
- `8080` : port public attendu pour joindre les agents de supervision.
- `8000` : port interne souvent utilisé par l'agent FastAPI dans son conteneur.

## Développement

```sh
make ruff       # analyser et corriger automatiquement le code avec ruff
make test       # exécuter les tests unitaires
make coverage   # exécuter les tests et afficher le rapport de couverture
make help       # lister toutes les commandes disponibles
```

## Docker

Construire et lancer le tableau de bord dans un conteneur :

```sh
docker build -t monitoring_dashboard .
docker run -p 8050:8050 monitoring_dashboard
```

Le tableau de bord est alors accessible sur http://localhost:8050.

## Intégration continue

Le pipeline GitLab CI (`.gitlab-ci.yml`) exécute les étapes suivantes :

1. **build-ci-image** : construit et pousse une image CI personnalisée (`Dockerfile.ci`).
2. **lint** : exécute `ruff` pour la qualité du code.
3. **test** : lance la suite de tests unitaires.
4. **coverage** : calcule et rapporte la couverture de tests.
5. **deploy** : construit l'image applicative (`Dockerfile`) et la pousse dans
   le registre de conteneurs GitLab (uniquement sur la branche `main`).
