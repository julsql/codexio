# Operations

## Upgrading from PostgreSQL 15

PostgreSQL 18 images store data under `/var/lib/postgresql/18/docker`, so the volume is mounted on
`/var/lib/postgresql`. A volume created with PostgreSQL 15 is not compatible: dump it first
(`pg_dump`), then `docker compose -f local-database.yml down -v` (**this deletes the volume**) and
restore the dump in the new container.

## Running from the repository on a server

If the site serves from the repository on a server, the web server user needs write access to the data folders (from `src/`):

```bash
mkdir -p database media/main/images/dedicaces media/main/images/exlibris
chmod -R 755 database/ media/
sudo chown -R www-data:www-data database/ media/
```

## Local container

`docker-compose-local.yml` reaches the database of `local-database.yml` only in production mode.
Stop it with `docker compose -f docker-compose-local.yml down`.
