# Harassment Pipeline

Pipeline de données sur les tweets de cyberharcèlement : nettoyage avec pandas, stockage dans MongoDB, exposition via une API FastAPI et orchestration avec Airflow.

Dataset : [Cyberbullying Classification](https://www.kaggle.com/datasets/andrewmvd/cyberbullying-classification) (`cyberbullying_tweets.csv`).

## Structure

```
├── data/                  # placer cyberbullying_tweets.csv ici
├── data_processing.py     # nettoyage + insertion MongoDB
├── main.py                # API FastAPI
├── dag.py                 # DAG Airflow
└── requirements.txt
```

## Prérequis

- Python 3.11+
- MongoDB en local sur le port 27017
- Docker Desktop (pour Airflow)

## Installation

```bash
python -m venv venv
venv\Scripts\activate          # Linux/Mac : source venv/bin/activate
pip install -r requirements.txt
```

Télécharger le dataset sur Kaggle et placer `cyberbullying_tweets.csv` dans `data/`.

## 1. Nettoyage et chargement

```bash
python data_processing.py
```

Le script :
- supprime les doublons ;
- supprime les mentions, les URLs et la ponctuation, puis met le texte en minuscules ;
- ajoute `tweet_length` et un `tweet_id` (uuid4) ;
- insère les tweets dans `harassment_db.tweets`.

Exemple de document :

```json
{
  "tweet_id": "0561d25b-0091-480b-bb51-2caa5f3ee012",
  "cleaned_tweet_text": "in other words katandandre your food was crapilicious mkr",
  "cyberbullying_type": "not_cyberbullying",
  "tweet_length": 57,
  "ingestion_date": "2026-12-14T10:54:42Z"
}
```

## 2. API

```bash
uvicorn main:app --reload
```

| Endpoint | Description |
|---|---|
| `GET /` | Message de bienvenue |
| `GET /tweets?skip=0&limit=10` | Liste paginée des tweets |
| `GET /stats` | Total, répartition par type, longueur moyenne |

Documentation interactive : http://127.0.0.1:8000/docs

Exemple de réponse `/stats` :

```json
{
  "total_tweets": 46697,
  "tweets_by_type": {"religion": 7963, "age": 7935, "ethnicity": 7849, "not_cyberbullying": 7733, "gender": 7727, "other_cyberbullying": 7490},
  "avg_tweet_length": 123.88
}
```

## 3. Airflow

Airflow est lancé avec Docker, à partir du `docker-compose.yaml` officiel placé à la racine du projet :

```bash
curl -LfO https://airflow.apache.org/docs/apache-airflow/stable/docker-compose.yaml
```

Dans la section `x-airflow-common` du fichier, ajouter :

```yaml
  environment:
    _PIP_ADDITIONAL_REQUIREMENTS: pymongo
    MONGO_URI: mongodb://host.docker.internal:27017
    CSV_PATH: /opt/airflow/project/data/cyberbullying_tweets.csv
  volumes:
    - ./dag.py:/opt/airflow/dags/dag.py
    - .:/opt/airflow/project
```

Puis :

```bash
echo AIRFLOW_UID=50000 > .env
docker compose up airflow-init
docker compose up -d
```

Ouvrir http://localhost:8080 (identifiants `airflow` / `airflow`), activer le DAG `simple_harassment_pipeline` et le lancer manuellement. La tâche `clean_and_load` exécute `data_processing.py`.

Arrêt : `docker compose down`
