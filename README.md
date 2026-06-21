# Peptide Protocol Library

Public, read-only reference library for peptide protocol notes, expected effects, reconstitution notes, supplies, and source metadata.

This app is intentionally separate from Peptide Power Assistant. It does not use Peptide Power login, dose logs, users, inventory, or private tracking data.

Important: this is a personal reference notebook and arithmetic helper only. Confirm peptide identity, dose, route, reconstitution, and schedule with a clinician or pharmacist.

## Local Development

```bash
cd /path/to/peptide-protocol-library
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install --upgrade pip
python3 -m pip install -r requirements.txt
uvicorn app.main:app --reload --port 8090
```

Open:

```text
http://127.0.0.1:8090
```

Run checks:

```bash
python3 -m py_compile app/*.py init_db.py import_protocols_csv.py export_protocols_csv.py
```

## Docker

Build and run locally:

```bash
docker compose up -d --build
```

Open:

```text
http://127.0.0.1:8090
```

## ZimaBoard Deployment

The ZimaOS compose file is:

```text
docker-compose.zima.yml
```

It uses:

```text
ghcr.io/skrems/peptide-protocol-library:v1.0
```

Import through the ZimaOS dashboard using **App Store > Custom Install > Import > Docker Compose**, or deploy by SSH:

```bash
cd /DATA/AppData/peptide-protocol-library/source
sudo env DOCKER_CONFIG=/DATA/AppData/peptide-protocol-library/docker-config \
  docker compose -f docker-compose.zima.yml pull
sudo env DOCKER_CONFIG=/DATA/AppData/peptide-protocol-library/docker-config \
  docker compose -f docker-compose.zima.yml up -d
```

The app listens on port `8090`.

## Publish Flow

1. Commit changes to `main`.
2. Tag a version:

```bash
git tag v1.0
git push origin main
git push origin v1.0
```

3. GitHub Actions publishes:

```text
ghcr.io/skrems/peptide-protocol-library:v1.0
```

4. Make the GHCR package public if the ZimaBoard should pull without Docker login.

## Data

The bundled SQLite file lives at:

```text
data/peptides.db
```

The app defaults to that bundled read-only library database. A different database can be selected with:

```text
PROTOCOL_LIBRARY_DB=/path/to/peptides.db
```

Do not point this app at the private Peptide Power Assistant database.
