# SmartCRM 360°

Plateforme décisionnelle Big Data et CRM intelligent. Le Sprint 1 fournit une infrastructure locale reproductible : PostgreSQL, Kafka KRaft, Kafka Connect/Debezium, Kafka UI, Spark/Delta Lake et MinIO.

## Prérequis

- Windows 11 avec Docker Desktop/WSL2, ou Linux avec Docker Engine.
- Docker Compose v2.
- Python 3.11 ou 3.12 pour les scripts hôtes.
- 16 Go de RAM minimum ; 32 Go recommandés pour les futurs profils complets.

Java n'est pas requis sur l'hôte : Java 17 est inclus dans les images Spark, Kafka et Debezium.

## Démarrage PowerShell

```powershell
Copy-Item .env.example .env
# Modifier les deux mots de passe dans .env avant le démarrage.
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe scripts\check_environment.py
docker compose -f docker-compose.yml -f docker-compose.16gb.yml --profile core config --quiet
docker compose -f docker-compose.yml -f docker-compose.16gb.yml --profile core up -d --build
.\.venv\Scripts\python.exe scripts\healthcheck.py
```

Interfaces : Kafka UI `http://localhost:8085`, Spark `http://localhost:8080`, MinIO `http://localhost:9001`, Kafka Connect `http://localhost:8083`.

## Scripts Windows

Les scripts racine utilisent le profil 16 Go et ne suppriment jamais les volumes :

```powershell
.\START_SMARTCRM.ps1    # démarre, initialise, contrôle et ouvre les interfaces disponibles
.\CHECK_SMARTCRM.ps1    # diagnostic sans réinstallation
.\OPEN_SMARTCRM.ps1     # ouvre uniquement les interfaces qui répondent réellement
.\RESTART_SMARTCRM.ps1  # arrêt propre puis démarrage
.\STOP_SMARTCRM.ps1     # arrêt sans option -v
```

`START_SMARTCRM.bat` permet le même démarrage par double-clic. Les composants futurs (Airflow, Superset, MLflow, Grafana, OpenMetadata et application CRM) ne sont pas annoncés comme disponibles tant que leurs profils et tests ne sont pas implémentés.

PostgreSQL est publié sur `localhost:55432` afin de ne pas perturber une instance locale existante sur `5432`.

L'arrêt normal préserve les volumes :

```powershell
docker compose -f docker-compose.yml -f docker-compose.16gb.yml --profile core down
```

Ne pas ajouter `-v` sauf si la suppression explicite de toutes les données du projet est voulue.

## Données Olist

Téléchargement automatique si le CLI Kaggle et ses identifiants sont disponibles :

```powershell
.\.venv\Scripts\python.exe scripts\download_data.py
```

Procédure manuelle : télécharger l'archive depuis Kaggle, puis :

```powershell
.\.venv\Scripts\python.exe scripts\download_data.py --input-zip C:\chemin\brazilian-ecommerce.zip
.\.venv\Scripts\python.exe scripts\profile_data.py data\raw\olist
```

Le script vérifie le ZIP, les neuf CSV attendus, leurs tailles et empreintes SHA-256. Si Kaggle est indisponible :

```powershell
.\.venv\Scripts\python.exe scripts\generate_data.py --events 10000 --seed 360
```

Les fichiers de secours portent toujours `data_origin=SYNTHETIC`.

## Décisions

- Kafka fonctionne sans ZooKeeper, en mode KRaft mono-nœud adapté au développement.
- Les versions sont fixées ; aucun tag `latest`.
- Les services futurs lourds seront ajoutés dans des profils séparés.
- Les secrets locaux résident dans `.env`, ignoré par Git.
- Les traitements Spark/Delta utilisent MinIO par API S3 et des volumes persistants.

Voir [ADR-001](docs/adr/001-sprint1-platform.md).

