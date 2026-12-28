# Album API

Every request needs the header `Authorization: Bearer <token>` (the token of your collection).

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
