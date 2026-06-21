# Project State

Last updated: 2026-06-20

## Summary

Peptide Protocol Library is a separate public/read-only reference app for peptide protocol notes, expected effects, reconstitution notes, supplies, and source metadata.

It intentionally stays separate from Peptide Power Assistant. It does not use or expose Peptide Power users, dose logs, inventory, credentials, or the private `app.db`.

## Local Project

```text
<local-projects-path>/peptide-protocol-library
```

## Runtime

FastAPI + SQLite:

```bash
uvicorn app.main:app --reload --port 8090
```

Local URL:

```text
http://127.0.0.1:8090
```

Health check:

```text
http://127.0.0.1:8090/healthz
```

## Data

Bundled read-only library database:

```text
data/peptides.db
```

The database contains protocol/reference content only. Do not point `PROTOCOL_LIBRARY_DB` at the private Peptide Power database.

Optional override:

```text
PROTOCOL_LIBRARY_DB=/path/to/peptides.db
```

## ZimaBoard

Recommended ZimaOS port:

```text
8090
```

Compose file:

```text
docker-compose.zima.yml
```

Pinned image:

```text
ghcr.io/skrems/peptide-protocol-library:v1.0
```

Use the same GHCR/ZimaBoard flow as Peptide Power:

```bash
sudo env DOCKER_CONFIG=/DATA/AppData/peptide-protocol-library/docker-config \
  docker compose -f docker-compose.zima.yml pull

sudo env DOCKER_CONFIG=/DATA/AppData/peptide-protocol-library/docker-config \
  docker compose -f docker-compose.zima.yml up -d
```

## Peptide Power Link

Peptide Power Assistant `v1.7` adds `/library` as a public redirect to this app.

Default behavior:

```text
http://<host>:8080/library -> http://<host>:8090/
```

This keeps LAN and remote-hostname access working without hard-coding an IP.
