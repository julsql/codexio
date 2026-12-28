# Codexio

Website of a comics and books collection, fed by Google Sheets. Django and PostgreSQL.

> [codexio.julsql.fr](https://codexio.julsql.fr)

<p align="center">
  <img src="docs/screenshots/album.jpg" alt="Comic sheet: cover, details, synopsis and signed copies" width="90%">
</p>

<p align="center">
  <img src="docs/screenshots/search.png" alt="Collection search with a comic sheet" width="49%">
  <img src="docs/screenshots/stats.png" alt="Collection statistics" width="49%">
</p>

## Features

- Collection search, comic sheets (synopsis, signed copies, ex-libris) and statistics
- Two collection profiles: comics (`BD`) and books (`BOOK`)
- Demo mode with sample data, user accounts and password reset
- ISBN metadata lookup from several providers, with caching
- Token-protected endpoints to add albums, update the database and manage photos

## Getting started

### Prerequisites

- Python 3.15
- Docker with Docker Compose (PostgreSQL)
- A Google Cloud service account with the Drive and Sheets APIs enabled

### Installation

```bash
git clone git@github.com:julsql/codexio.git
cd codexio
python3 -m venv env && source env/bin/activate
pip install -r requirements.txt
```

Save the service account key as `src/config/google-project.json`, give its `client_email` access to
your sheet, and create `src/config/.env` (see [Configuration](#configuration)).

### Run

```bash
docker compose -f local-database.yml up -d   # PostgreSQL on port 5442
cd src/
python3 manage.py migrate
python3 manage.py runserver                  # http://localhost:8000
```

Use the demo mode from the login page, or `python3 manage.py createsuperuser`. A database volume from
PostgreSQL 15 is not compatible: dump it before upgrading.

To run the website in a container instead, set `DJANGO_ENV=production` and `EMAIL_HOST_PASSWORD`, then
`docker compose -f docker-compose-local.yml up --build`.

## Configuration

Read from the environment or `src/config/.env`; see [`.env.example`](.env.example) (adjust its database
credentials to match `local-database.yml`).

| Variable | Description |
|----------|-------------|
| `SECRET_KEY` | Django secret key |
| `DEBUG` | `True` or `False` |
| `DJANGO_ENV` | `development` (database on `localhost:5442`), `test` (`localhost:5452`) or `production` |
| `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` | Database credentials |
| `GSHEET_CREDENTIALS` | Service account key, relative to `src/` |
| `GOOGLE_BOOK_KEY` | Google Books API key |
| `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD` | Sender and SMTP password (password in `production` only) |
| `ALBUM_CACHE_TTL_DAYS` | Provider cache lifetime (default 30, `0` disables) |
| `SERVER_HOST`, `SITE_URL` | Extra allowed host, public URL |

## Usage

The API needs the header `Authorization: Bearer <token>` (the token of your collection).

- `POST /upload/dedicace/<isbn>/` and `POST /upload/exlibris/<isbn>/`: upload a photo (form key `file`)
- `GET /infos/<isbn>/`: metadata of an album, without writing to the sheet; `?source=<name>` queries a
  single provider (`bdphile`, `bdgest`, `bdfugue`, `bdgoogle`, `googlebooks`, `bnf`, `openlibrary`)

```bash
curl -H "Authorization: Bearer <token>" https://codexio.julsql.fr/infos/<isbn>/
```

Provider selection and caching: [docs/api.md](docs/api.md).

## Tests

With the local database running and `src/config/.env` in place:

```bash
cd src/
python3 manage.py test
```

Some tests call the real Google APIs and provider websites: they need credentials and network access.

## Deployment

A push to `main` builds the image, pushes it to GHCR and **redeploys production** on k3s (manifests in
[`k3s-manifests`](https://github.com/julsql/k3s-manifests)).

Database upgrade and server permissions: [docs/operations.md](docs/operations.md).
