# Codexio

My comics collection website: a Django project that displays my collection of comics (and books), fed by Google Sheets.

> Website available at [codexio.julsql.fr](https://codexio.julsql.fr)

## Screenshots

<p align="center">
  <img src="docs/screenshots/album.jpg" alt="Comic sheet: cover, details, synopsis and signed copies" width="90%">
</p>

<p align="center">
  <img src="docs/screenshots/search.png" alt="Collection search with a comic sheet" width="49%">
  <img src="docs/screenshots/stats.png" alt="Collection statistics" width="49%">
</p>

<sub>Screenshots taken in demo mode ("mode témoin"), with sample data.</sub>

## Table of contents

- [Features](#features)
- [Stack](#stack)
- [App structure](#app-structure)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration](#configuration)
- [Docker](#docker)
- [Tests](#tests)
- [API](#api)
- [Deployment](#deployment)
- [Author](#author)

## Features

- Collection search and comic sheets (details, synopsis, signed copies, ex-libris).
- Collection statistics.
- Two collection profiles: comics (`BD`) and books (`BOOK`).
- Demo mode with sample data, user accounts and password reset.
- ISBN metadata lookup from several providers, with caching.
- Token-protected endpoints to add albums, update the database and manage photos.

## Stack

- Python 3.15, Django 6.1
- PostgreSQL 18
- Google Sheets / Drive APIs (gspread)
- Docker, GitHub Actions, GitHub Container Registry, k3s

## App structure

- [static/](src/main/static): files used by the website (images, documents, CSS, JavaScript…)
- [templates/](src/main/core/infrastructure/interface_adapters/templates): the main HTML templates
- [core/](src/main/core): the core of the project, using a hexagonal architecture:
    - application: application use cases (business logic orchestration)
    - domain: models, business rules, interfaces
    - infrastructure: adapters for APIs, database, file system, views
- [clean_data/](src/main/clean_data): scripts to clean the data
- [config/](src/config): Django settings files (urls, wsgi, settings)
- [manage.py](src/manage.py): the main file that runs the website

## Prerequisites

- Python 3.15 and pip
- Docker with Docker Compose (for PostgreSQL)
- A Google Cloud project with a service account

## Installation

1. Clone the repository

    ```bash
    git clone git@github.com:julsql/codexio.git
    cd codexio
    ```

2. Set up Google access. Create a project in the Google Cloud console and enable:

    - Google Drive API
    - Google Sheets API

    Save the service account key as `src/config/google-project.json`, and give the `client_email` of that account access to your sheet.

3. Create `src/config/.env` (see [Configuration](#configuration))

    ```dotenv
    SECRET_KEY=change-me-to-a-long-random-string
    DEBUG=True
    DJANGO_ENV=development
    POSTGRES_USER=user
    POSTGRES_PASSWORD=password
    POSTGRES_DB=book
    EMAIL_HOST_USER=you@example.com
    GSHEET_CREDENTIALS=config/google-project.json
    GOOGLE_BOOK_KEY=your-google-api-key
    ```

4. Create the virtual environment and install the libraries

    ```bash
    python3 -m venv env
    source env/bin/activate
    pip install -r requirements.txt
    ```

5. Start the local PostgreSQL 18 database (port 5442)

    ```bash
    docker compose -f local-database.yml up -d
    ```

    > PostgreSQL 18 images store data under `/var/lib/postgresql/18/docker`, so the volume is
    > mounted on `/var/lib/postgresql`. A volume created with the former PostgreSQL 15 setup is
    > not compatible: dump it first (`pg_dump`), then `docker compose -f local-database.yml down -v`
    > and restore the dump in the new container.

6. Create the tables and launch the website on http://localhost:8000

    ```bash
    cd src/
    python3 manage.py migrate
    python3 manage.py runserver
    ```

    Use the demo mode from the login page, or create an account with `python3 manage.py createsuperuser`.

7. To leave the virtual environment

    ```bash
    deactivate
    ```

### Running on a server

If the site serves from the repository on a server, the web server user needs write access to the data folders (from `src/`):

```bash
mkdir -p database media/main/images/dedicaces media/main/images/exlibris
chmod -R 755 database/ media/
sudo chown -R www-data:www-data database/ media/
```

## Configuration

Settings are read from the environment or from `src/config/.env`. [`.env.example`](.env.example) lists the usual variables; adjust its database credentials to match `local-database.yml`.

| Variable | Description |
|----------|-------------|
| `SECRET_KEY` | Django secret key. |
| `DEBUG` | `True` or `False`. |
| `DJANGO_ENV` | `development` (database on `localhost:5442`), `test` (`localhost:5452`) or `production` (host `postgres:5432`, SMTP emails). |
| `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` | Database credentials. |
| `GSHEET_CREDENTIALS` | Path to the service account key, relative to `src/`. |
| `GOOGLE_BOOK_KEY` | Google Books API key. |
| `EMAIL_HOST_USER` | Sender address. |
| `EMAIL_HOST_PASSWORD` | SMTP (Gmail) password, required in `production` only. |
| `ALBUM_CACHE_TTL_DAYS` | Lifetime of cached provider answers (default 30, `0` disables). |
| `SERVER_HOST` | Extra allowed host (default `127.0.0.1`). |
| `SITE_URL` | Public URL used for canonical links and the sitemap. |

## Docker

`docker-compose-local.yml` runs the website in a container. It reaches the database of `local-database.yml` only in production mode, so set `DJANGO_ENV=production` and `EMAIL_HOST_PASSWORD` in `src/config/.env`, then:

```bash
docker compose -f local-database.yml up -d
docker compose -f docker-compose-local.yml up --build
```

The website is on http://localhost:8000.

To shut down:

```bash
docker compose -f docker-compose-local.yml down
```

## Tests

With the local database running and `src/config/.env` in place:

```bash
cd src/
python3 manage.py test
```

Some tests call the real Google APIs and book provider websites: they need valid credentials and network access.

## API

Every request needs the header `Authorization: Bearer <token>`, where the token is the one of your collection.

### Upload a photo

Send a `POST` request with a form containing the file under the key `file`:

- `https://codexio.julsql.fr/upload/dedicace/<isbn>/` for a signed copy
- `https://codexio.julsql.fr/upload/exlibris/<isbn>/` for an ex-libris

### Album information

Fetch the metadata for an ISBN as JSON, without writing anything to the sheet:

```bash
curl -H "Authorization: Bearer <token>" https://codexio.julsql.fr/infos/<isbn>/
```

By default every provider of the collection's profile is queried and the results are merged. Add `?source=<name>` to query a single one, which is useful to check whether a given site is reachable from the server:

| Profile | Sources |
|---------|---------|
| BD      | `bdphile`, `bdgest`, `bdfugue`, `bdgoogle` |
| BOOK    | `googlebooks`, `bnf`, `openlibrary` |

`bdfugue` is left out of the default merge (Cloudflare challenges the server) but can still be queried alone with `?source=bdfugue`.

```bash
curl -H "Authorization: Bearer <token>" "https://codexio.julsql.fr/infos/<isbn>/?source=bdgest"
```

An unknown source answers `400` with the list of valid ones.

Provider answers are cached in Postgres, so the same ISBN is never scraped twice from the same site while the entry is valid. `ALBUM_CACHE_TTL_DAYS` sets how long an entry stays valid (default 30 days, `0` disables the cache). Only successful lookups are stored: a quota error or a blocked request never gets frozen in the cache.

## Deployment

Deployment is fully automated and runs on k3s.

1. On every push to `main`, the [`docker.yml`](.github/workflows/docker.yml) CI workflow builds the Docker image and pushes it to GitHub Container Registry (GHCR).
2. Deployment is automatic: after the push, the CI pings the server (Keel webhook), which updates its pods. No SSH, no manual `kubectl`.

The Kubernetes manifests (deployment, service, ingress…) live in the [`k3s-manifests`](https://github.com/julsql/k3s-manifests) repository. There is nothing to do by hand: merge to `main` and Keel rolls out the new image.

## Author

- JulSql
